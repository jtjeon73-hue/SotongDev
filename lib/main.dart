import 'package:flutter/material.dart';

import 'app.dart';
import 'providers/app_state.dart';
import 'services/local_storage.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  final storage = await LocalStorage.create();
  final appState = AppState(storage);
  await appState.load();

  runApp(SotongDevApp(storage: storage, appState: appState));
}
