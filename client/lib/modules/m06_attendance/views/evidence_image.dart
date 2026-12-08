import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../../core/api_client.dart';

/// Anh bang chung / anh doi chieu, tai tu server qua socket. Cham de phong to.
class EvidenceImage extends StatelessWidget {
  const EvidenceImage({super.key, required this.path, this.size = 48, this.radius = 8});

  final String? path;
  final double size;
  final double radius;

  @override
  Widget build(BuildContext context) {
    final path = this.path ?? '';
    final muted = Theme.of(context).colorScheme.onSurfaceVariant;
    if (path.isEmpty) {
      return SizedBox(width: size, height: size, child: Icon(Icons.image_not_supported_outlined, color: muted));
    }
    return FutureBuilder<Uint8List>(
      future: context.read<ApiClient>().loadImage(path),
      builder: (context, snapshot) {
        final bytes = snapshot.data;
        if (bytes == null) {
          return SizedBox(
            width: size,
            height: size,
            child: Icon(snapshot.hasError ? Icons.broken_image_outlined : Icons.image_outlined, color: muted),
          );
        }
        return InkWell(
          borderRadius: BorderRadius.circular(radius),
          onTap: () => _zoom(context, bytes),
          child: ClipRRect(
            borderRadius: BorderRadius.circular(radius),
            child: Image.memory(bytes, width: size, height: size, fit: BoxFit.cover, gaplessPlayback: true, errorBuilder: _broken),
          ),
        );
      },
    );
  }

  static void _zoom(BuildContext context, Uint8List bytes) => showDialog<void>(
        context: context,
        builder: (context) => Dialog(
          clipBehavior: Clip.antiAlias,
          child: Stack(
            children: [
              InteractiveViewer(child: Image.memory(bytes, fit: BoxFit.contain, errorBuilder: _broken)),
              Positioned(
                right: 4,
                top: 4,
                child: IconButton.filledTonal(onPressed: () => Navigator.pop(context), icon: const Icon(Icons.close)),
              ),
            ],
          ),
        ),
      );

  static Widget _broken(BuildContext context, Object error, StackTrace? stack) =>
      const Center(child: Icon(Icons.broken_image_outlined));
}
