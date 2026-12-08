import 'package:flutter/material.dart';

import '../core/api_client.dart';
import '../core/socket_client.dart';
import '../core/theme.dart';

/// Trang thai duong truyen: socket cua client (IP:cong) noi toi socket cua server (IP:cong).
class ConnectionStatus extends StatelessWidget {
  const ConnectionStatus({super.key, required this.api, this.compact = false});

  final ApiClient api;

  /// Ban gon tren thanh tieu de: chi hien server, chi tiet trong chu thich khi re chuot.
  final bool compact;

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<LinkInfo>(
      valueListenable: api.link,
      builder: (context, link, _) {
        final (color, label) = switch (link.state) {
          LinkState.connected => (AppColors.success, 'Đã kết nối'),
          LinkState.connecting => (AppColors.warning, 'Đang kết nối…'),
          LinkState.disconnected => (AppColors.danger, 'Chưa kết nối'),
        };
        final route = link.isConnected ? 'TCP ${link.local} → ${link.remote}' : 'Máy chủ ${api.server}';
        final dot = Icon(Icons.circle, size: 10, color: color);
        if (compact) {
          return Tooltip(
            message: '$label\n$route',
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              dot,
              const SizedBox(width: 6),
              Text(link.isConnected ? 'TCP ${link.remote}' : label, style: const TextStyle(fontSize: 12.5)),
            ]),
          );
        }
        return Row(children: [
          dot,
          const SizedBox(width: 8),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(label, style: TextStyle(color: color, fontWeight: FontWeight.w600)),
              Text(route, style: const TextStyle(fontSize: 12.5)),
            ]),
          ),
        ]);
      },
    );
  }
}
