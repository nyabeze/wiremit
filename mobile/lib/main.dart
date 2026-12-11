
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

void main() {
  runApp(const WiremitApp());
}

class WiremitApp extends StatelessWidget {
  const WiremitApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: true,
      title: 'Wiremit',
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF102C46),
        ),
        scaffoldBackgroundColor: const Color(0xFFF5F7FA),
      ),
      home: const TransferScreen(),
    );
  }
}

class TransferScreen extends StatefulWidget {
  const TransferScreen({super.key});

  @override
  State<TransferScreen> createState() => _TransferScreenState();
}

class _TransferScreenState extends State<TransferScreen> {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000/api',
  );

  final customerController = TextEditingController(text: '1');
  final recipientController = TextEditingController(text: '1');
  final amountController = TextEditingController();

  bool loading = false;
  bool fetching = false;

  List<dynamic> transfers = [];

  @override
  void initState() {
    super.initState();
    loadTransfers();
  }

  @override
  void dispose() {
    customerController.dispose();
    recipientController.dispose();
    amountController.dispose();
    super.dispose();
  }

  Future<void> loadTransfers() async {
    final customerId = int.tryParse(customerController.text);

    if (customerId == null) return;

    setState(() => fetching = true);

    try {
      final response = await http.get(
        Uri.parse('$baseUrl/customers/$customerId/transfers'),
      );

      if (response.statusCode == 200) {
        setState(() {
          transfers = jsonDecode(response.body) as List<dynamic>;
        });
      } else {
        showMessage('Could not load transfer history.');
      }
    } catch (e) {
      showMessage('Unable to connect to the server.');
    } finally {
      if (mounted) {
        setState(() => fetching = false);
      }
    }
  }

  Future<void> createTransfer() async {
    final customerId = int.tryParse(customerController.text);
    final recipientId = int.tryParse(recipientController.text);
    final amount = double.tryParse(amountController.text);

    if (customerId == null ||
        recipientId == null ||
        amount == null ||
        amount < 10 ||
        amount > 1000) {
      showMessage('Enter valid IDs and an amount between \$10 and \$1,000.');
      return;
    }

    setState(() => loading = true);

    try {
      final response = await http.post(
        Uri.parse('$baseUrl/transfers'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'customerId': customerId,
          'recipientId': recipientId,
          'amount': amount.toStringAsFixed(2),
        }),
      );

      if (response.statusCode == 201) {
        amountController.clear();

        showMessage('Transfer created successfully.');

        await loadTransfers();
      } else {
        final error = jsonDecode(response.body);
        showMessage('Transfer failed: $error');
      }
    } catch (e) {
      showMessage('Unable to connect to the server.');
    } finally {
      if (mounted) {
        setState(() => loading = false);
      }
    }
  }

  void showMessage(String message) {
    if (!mounted) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  Widget buildInput(
    String label,
    TextEditingController controller, {
    bool decimal = false,
  }) {
    return TextField(
      controller: controller,
      keyboardType: decimal
          ? const TextInputType.numberWithOptions(decimal: true)
          : TextInputType.number,
      decoration: InputDecoration(
        labelText: label,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
        ),
      ),
    );
  }

  Widget buildTransferCard(dynamic transfer) {
    final status = transfer['status'].toString();

    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: ListTile(
        title: Text(
          'Transfer #${transfer['id']}',
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Text(
          'Recipient ID: ${transfer['recipientId']}\n'
          'Status: $status',
        ),
        isThreeLine: true,
        trailing: Text(
          '\$${transfer['total']}',
          style: const TextStyle(
            fontWeight: FontWeight.bold,
            fontSize: 16,
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text(
          'wiremit',
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        actions: [
          IconButton(
            onPressed: loadTransfers,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),

      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(18),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Send money',
                style: TextStyle(
                  fontSize: 27,
                  fontWeight: FontWeight.bold,
                ),
              ),

              const SizedBox(height: 5),

              const Text(
                'Create and manage your transfers.',
                style: TextStyle(color: Colors.grey),
              ),

              const SizedBox(height: 24),

              Card(
                child: Padding(
                  padding: const EdgeInsets.all(18),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'New transfer',
                        style: TextStyle(
                          fontSize: 19,
                          fontWeight: FontWeight.bold,
                        ),
                      ),

                      const SizedBox(height: 20),

                      buildInput('Customer ID', customerController),

                      const SizedBox(height: 14),

                      buildInput('Recipient ID', recipientController),

                      const SizedBox(height: 14),

                      buildInput(
                        'Amount (USD)',
                        amountController,
                        decimal: true,
                      ),

                      const SizedBox(height: 20),

                      SizedBox(
                        width: double.infinity,
                        height: 50,
                        child: FilledButton(
                          onPressed: loading ? null : createTransfer,
                          child: loading
                              ? const CircularProgressIndicator()
                              : const Text('Create transfer'),
                        ),
                      ),
                    ],
                  ),
                ),
              ),

              const SizedBox(height: 28),

              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text(
                    'Recent transfers',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),

                  TextButton(
                    onPressed: loadTransfers,
                    child: const Text('Refresh'),
                  ),
                ],
              ),

              if (fetching)
                const Center(
                  child: CircularProgressIndicator(),
                )
              else if (transfers.isEmpty)
                const Center(
                  child: Padding(
                    padding: EdgeInsets.all(24),
                    child: Text('No transfers found.'),
                  ),
                )
              else
                ...transfers.map(buildTransferCard),
            ],
          ),
        ),
      ),
    );
  }
}
