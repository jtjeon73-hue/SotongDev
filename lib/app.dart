import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'providers/app_state.dart';
import 'routing/app_router.dart';
import 'services/storage_interface.dart';
import 'theme/app_scroll_behavior.dart';
import 'theme/app_theme.dart';

class SotongDevApp extends StatelessWidget {
  const SotongDevApp({
    super.key,
    required this.storage,
    required this.appState,
  });

  final LearningStorage storage;
  final AppState appState;

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider.value(
      value: appState,
      child: MaterialApp.router(
        title: 'SotongDev',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.dark,
        scrollBehavior: const AppScrollBehavior(),
        routerConfig: createAppRouter(),
      ),
    );
  }
}
