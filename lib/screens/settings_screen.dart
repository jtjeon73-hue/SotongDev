import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../models/enums.dart';
import '../providers/app_state.dart';
import '../theme/app_theme.dart';
import '../widgets/section_card.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final settings = appState.settings;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 640),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('설정', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 24),
              SectionCard(
                title: '학습',
                icon: Icons.school_outlined,
                child: Column(
                  children: [
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('일일 학습 목표 (분)'),
                      subtitle: Slider(
                        value: settings.dailyGoalMinutes.toDouble(),
                        min: 10,
                        max: 120,
                        divisions: 11,
                        label: '${settings.dailyGoalMinutes}분',
                        onChanged: (v) {
                          appState.updateSettings(
                            settings.copyWith(dailyGoalMinutes: v.round()),
                          );
                        },
                      ),
                    ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('오늘의 팁 표시'),
                      value: settings.showTips,
                      onChanged: (v) => appState.updateSettings(
                        settings.copyWith(showTips: v),
                      ),
                    ),
                    DropdownButtonFormField<ContentDomain?>(
                      initialValue: settings.preferredDomain,
                      decoration: const InputDecoration(labelText: '선호 도메인'),
                      items: [
                        const DropdownMenuItem(value: null, child: Text('없음')),
                        ...ContentDomain.values.map(
                          (d) =>
                              DropdownMenuItem(value: d, child: Text(d.label)),
                        ),
                      ],
                      onChanged: (v) => appState.updateSettings(
                        settings.copyWith(preferredDomain: v),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 16),
              SectionCard(
                title: '인터페이스',
                icon: Icons.dashboard_customize_outlined,
                child: SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const Text('사이드바 접기'),
                  subtitle: const Text('데스크톱에서 사이드바를 좁게 표시'),
                  value: appState.sidebarCollapsed,
                  onChanged: (_) => appState.toggleSidebarCollapsed(),
                ),
              ),
              const SizedBox(height: 16),
              SectionCard(
                title: '정보',
                icon: Icons.info_outline,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'SotongDev v1.0.0',
                      style: Theme.of(context).textTheme.titleSmall,
                    ),
                    const SizedBox(height: 4),
                    Text(
                      '개발자·프로그래머 전문 학습 플랫폼',
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: AppColors.textSecondary,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
