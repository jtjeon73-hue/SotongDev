import 'package:flutter/material.dart';

import '../models/enums.dart';
import '../theme/app_theme.dart';

class DifficultyBadge extends StatelessWidget {
  const DifficultyBadge({
    super.key,
    required this.difficulty,
    this.compact = false,
  });

  final Difficulty difficulty;
  final bool compact;

  Color get _color {
    switch (difficulty) {
      case Difficulty.beginner:
      case Difficulty.basic:
        return AppColors.teal;
      case Difficulty.practical:
      case Difficulty.intermediate:
        return AppColors.electricBlue;
      case Difficulty.advanced:
      case Difficulty.senior:
        return AppColors.purple;
      case Difficulty.architect:
      case Difficulty.mustKnow:
        return AppColors.warning;
      case Difficulty.aiUsage:
        return AppColors.success;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: EdgeInsets.symmetric(
        horizontal: compact ? 6 : 10,
        vertical: compact ? 2 : 4,
      ),
      decoration: BoxDecoration(
        color: _color.withValues(alpha: 0.15),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: _color.withValues(alpha: 0.45)),
      ),
      child: Text(
        difficulty.label,
        style: Theme.of(context).textTheme.labelSmall?.copyWith(
          color: _color,
          fontWeight: FontWeight.w600,
          fontSize: compact ? 10 : 11,
        ),
      ),
    );
  }
}
