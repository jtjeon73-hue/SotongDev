import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../models/enums.dart';
import '../models/lesson.dart';
import '../theme/app_theme.dart';
import '../theme/responsive.dart';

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
  bool? _wrapOverride;

  bool _effectiveWrap(BuildContext context) =>
      _wrapOverride ?? Breakpoints.isMobile(context);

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
    final isMobile = Breakpoints.isMobile(context);
    final wrap = _effectiveWrap(context);

    return Container(
      width: double.infinity,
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
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            color: AppColors.sidebarBg,
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    [
                      example.exampleType.label,
                      example.language.toUpperCase(),
                      if (example.filename != null) example.filename!,
                    ].join(' · '),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: AppTheme.codeStyle(
                      fontSize: 11,
                      color: AppColors.electricBlue,
                    ),
                  ),
                ),
                IconButton(
                  tooltip: wrap ? '가로 스크롤' : '줄바꿈',
                  visualDensity: VisualDensity.compact,
                  icon: Icon(
                    wrap ? Icons.wrap_text : Icons.swap_horiz,
                    size: 18,
                    color: AppColors.textSecondary,
                  ),
                  onPressed: () => setState(() => _wrapOverride = !wrap),
                ),
                IconButton(
                  tooltip: '복사',
                  visualDensity: VisualDensity.compact,
                  icon: const Icon(Icons.copy, size: 18),
                  color: AppColors.textSecondary,
                  onPressed: () => _copy(example.code),
                ),
              ],
            ),
          ),
          if (example.runMethod != null)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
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
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 0),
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
            child: _buildCodeBody(codeStyle, isMobile, wrap),
          ),
          if (widget.showExpectedOutput && example.expectedOutput.isNotEmpty)
            Container(
              width: double.infinity,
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

  Widget _buildCodeBody(TextStyle codeStyle, bool isMobile, bool wrap) {
    final code = widget.example.code;

    // Wrapped mode: soft-wrap selectable text. No nested scroll.
    if (wrap) {
      return SelectableText(code, style: codeStyle);
    }

    // Horizontal peek mode: plain Text so vertical page drags are not claimed
    // by text selection / nested scroll gesture arenas.
    return ScrollConfiguration(
      behavior: ScrollConfiguration.of(
        context,
      ).copyWith(scrollbars: !isMobile, overscroll: false),
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        primary: false,
        physics: const ClampingScrollPhysics(),
        child: Text(code, style: codeStyle),
      ),
    );
  }
}
