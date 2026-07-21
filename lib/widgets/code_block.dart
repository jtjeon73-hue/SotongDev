import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../models/lesson.dart';
import '../models/enums.dart';
import '../theme/app_theme.dart';

class CodeBlock extends StatefulWidget {
  const CodeBlock({
    super.key,
    required this.example,
    this.showExpectedOutput = true,
  });

  final CodeExample example;
  final bool showExpectedOutput;

  @override
  State<CodeBlock> createState() => _CodeBlockState();
}

class _CodeBlockState extends State<CodeBlock> {
  bool _wrap = false;

  Future<void> _copy(String text) async {
    await Clipboard.setData(ClipboardData(text: text));
    if (!mounted) return;
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(const SnackBar(content: Text('코드가 클립보드에 복사되었습니다')));
  }

  @override
  Widget build(BuildContext context) {
    final example = widget.example;
    final codeStyle = AppTheme.codeStyle();

    return Container(
      decoration: BoxDecoration(
        color: AppColors.navyLight,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: example.isBadExample ? AppColors.error : AppColors.border,
        ),
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            color: AppColors.sidebarBg,
            child: Row(
              children: [
                Flexible(
                  child: SingleChildScrollView(
                    scrollDirection: Axis.horizontal,
                    child: Row(
                      children: [
                        _Badge(text: example.exampleType.label),
                        const SizedBox(width: 6),
                        _Badge(text: example.language.toUpperCase()),
                        if (example.filename != null) ...[
                          const SizedBox(width: 8),
                          Text(
                            example.filename!,
                            style: AppTheme.codeStyle(
                              fontSize: 12,
                              color: AppColors.textSecondary,
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
                ),
                IconButton(
                  tooltip: _wrap ? '가로 스크롤' : '줄바꿈',
                  icon: Icon(
                    _wrap ? Icons.wrap_text : Icons.swap_horiz,
                    size: 18,
                    color: AppColors.textSecondary,
                  ),
                  onPressed: () => setState(() => _wrap = !_wrap),
                ),
                IconButton(
                  tooltip: '복사',
                  icon: const Icon(Icons.copy, size: 18),
                  color: AppColors.textSecondary,
                  onPressed: () => _copy(example.code),
                ),
              ],
            ),
          ),
          if (example.runMethod != null)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
              child: Text(
                '실행: ${example.runMethod}',
                style: Theme.of(
                  context,
                ).textTheme.bodySmall?.copyWith(color: AppColors.textMuted),
              ),
            ),
          if (example.verifiedAt != null ||
              example.verificationStatus != VerificationStatus.needsReview)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
              child: Text(
                '검증: ${example.verificationStatus.label}${example.verifiedAt != null ? ' (${example.verifiedAt})' : ''}',
                style: Theme.of(
                  context,
                ).textTheme.labelSmall?.copyWith(color: AppColors.teal),
              ),
            ),
          if (example.title != null)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
              child: Text(
                example.title!,
                style: Theme.of(
                  context,
                ).textTheme.titleSmall?.copyWith(color: AppColors.teal),
              ),
            ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: _wrap
                ? SelectableText(example.code, style: codeStyle)
                : SingleChildScrollView(
                    scrollDirection: Axis.horizontal,
                    child: SelectableText(example.code, style: codeStyle),
                  ),
          ),
          if (widget.showExpectedOutput && example.expectedOutput.isNotEmpty)
            Container(
              decoration: const BoxDecoration(
                border: Border(top: BorderSide(color: AppColors.border)),
              ),
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '예상 출력',
                    style: Theme.of(
                      context,
                    ).textTheme.labelLarge?.copyWith(color: AppColors.teal),
                  ),
                  const SizedBox(height: 8),
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppColors.deepNavy,
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: AppColors.border),
                    ),
                    child: SelectableText(
                      example.expectedOutput,
                      style: AppTheme.codeStyle(color: AppColors.success),
                    ),
                  ),
                ],
              ),
            ),
          if (example.explanation != null)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
              child: Text(
                example.explanation!,
                style: Theme.of(
                  context,
                ).textTheme.bodySmall?.copyWith(color: AppColors.textSecondary),
              ),
            ),
        ],
      ),
    );
  }
}

class _Badge extends StatelessWidget {
  const _Badge({required this.text});

  final String text;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: AppColors.electricBlue.withValues(alpha: 0.2),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(
          color: AppColors.electricBlue.withValues(alpha: 0.5),
        ),
      ),
      child: Text(
        text,
        style: AppTheme.codeStyle(fontSize: 11, color: AppColors.electricBlue),
      ),
    );
  }
}
