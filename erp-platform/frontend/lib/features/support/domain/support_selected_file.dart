import 'dart:typed_data';

class SupportSelectedFile {
  const SupportSelectedFile({required this.name, required this.bytes});

  final String name;
  final Uint8List bytes;

  int get size => bytes.length;
}
