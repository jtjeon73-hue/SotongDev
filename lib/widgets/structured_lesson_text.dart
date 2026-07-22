import 'package:flutter/material.dart';

import '../theme/app_theme.dart';

/// Renders lesson text with 【section】 markers as titled blocks and callouts.
class StructuredLessonText extends StatelessWidget {
  const StructuredLessonText(this.text, {super.key});

  final String text;

  static final _sectionPattern = RegExp(r'【([^】]+)】');

  @override
  Widget build(BuildContext context) {
    if (!_sectionPattern.hasMatch(text)) {
      return SelectableText(text, style: Theme.of(context).textTheme.bodyLarge);
    }

    final parts = <Widget>[];
    var cursor = 0;
    for (final match in _sectionPattern.allMatches(text)) {
      if (match.start > cursor) {
        final lead = text.substring(cursor, match.start).trim();
        if (lead.isNotEmpty) {
          parts.add(_bodyText(context, lead));
          parts.add(const SizedBox(height: 10));
        }
      }

      final title = match.group(1) ?? '';
      final next = _sectionPattern
          .allMatches(text)
          .where((m) => m.start > match.start);
      final end = next.isEmpty ? text.length : next.first.start;
      final body = text.substring(match.end, end).trim();

      parts.add(_SectionBlock(title: title, body: body));
      parts.add(const SizedBox(height: 12));
      cursor = end;
    }

    if (cursor < text.length) {
      final tail = text.substring(cursor).trim();
      if (tail.isNotEmpty) {
        parts.add(_bodyText(context, tail));
      }
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: parts,
    );
  }

  Widget _bodyText(BuildContext context, String value) {
    return SelectableText(value, style: Theme.of(context).textTheme.bodyLarge);
  }
}

class _SectionBlock extends StatelessWidget {
  const _SectionBlock({required this.title, required this.body});

  final String title;
  final String body;

  bool get _isCaution =>
      title.contains('주의') ||
      title.contains('금지') ||
      title.contains('나쁜') ||
      title.contains('실패');

  bool get _isKey =>
      title.contains('핵심') || title.contains('배우는') || title.contains('개념');

  @override
  Widget build(BuildContext context) {
    final bg = _isCaution
        ? AppColors.warning.withValues(alpha: 0.12)
        : (_isKey
              ? AppColors.electricBlue.withValues(alpha: 0.1)
              : AppColors.cardBg);
    final border = _isCaution
        ? AppColors.warning
        : (_isKey ? AppColors.electricBlue : AppColors.border);
    final icon = _isCaution
        ? Icons.warning_amber_rounded
        : (_isKey ? Icons.lightbulb_outline : Icons.subdirectory_arrow_right);

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: border.withValues(alpha: 0.35)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, size: 18, color: border),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  title,
                  style: Theme.of(context).textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: border,
                  ),
                ),
              ),
            ],
          ),
          if (body.isNotEmpty) ...[
            const SizedBox(height: 8),
            SelectableText(body, style: Theme.of(context).textTheme.bodyMedium),
          ],
        ],
      ),
    );
  }
}

/// Highlight box for summaries and takeaways.
class LessonHighlightBox extends StatelessWidget {
  const LessonHighlightBox({
    super.key,
    required this.title,
    required this.child,
    this.icon = Icons.auto_stories_outlined,
  });

  final String title;
  final Widget child;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [
            AppColors.electricBlue.withValues(alpha: 0.08),
            AppColors.teal.withValues(alpha: 0.06),
          ],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: AppColors.electricBlue.withValues(alpha: 0.25),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, size: 20, color: AppColors.electricBlue),
              const SizedBox(width: 8),
              Text(
                title,
                style: Theme.of(context).textTheme.titleSmall?.copyWith(
                  fontWeight: FontWeight.w700,
                  color: AppColors.electricBlue,
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          child,
        ],
      ),
    );
  }
}
