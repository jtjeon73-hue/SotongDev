import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class QuizScreen extends StatefulWidget {
  const QuizScreen({super.key, required this.quizId});

  final String quizId;

  @override
  State<QuizScreen> createState() => _QuizScreenState();
}

class _QuizScreenState extends State<QuizScreen> {
  int? _selected;
  bool _submitted = false;

  void _retry() {
    setState(() {
      _selected = null;
      _submitted = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final quiz = ContentRepository.instance.quizById(widget.quizId);
    final appState = context.watch<AppState>();

    if (quiz == null) {
      return const Center(
        child: EmptyContentPlaceholder(
          message: '퀴즈를 찾을 수 없습니다.\n콘텐츠가 곧 등록됩니다.',
          icon: Icons.quiz_outlined,
        ),
      );
    }

    final bookmarked = appState.isBookmarked(quiz.id);
    final isCorrect = _submitted && _selected == quiz.correctIndex;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 720),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Text(
                      quiz.type.label,
                      style: Theme.of(
                        context,
                      ).textTheme.labelLarge?.copyWith(color: AppColors.teal),
                    ),
                  ),
                  DifficultyBadge(difficulty: quiz.difficulty),
                  IconButton(
                    tooltip: '북마크',
                    onPressed: () => appState.toggleBookmark(quiz.id),
                    icon: Icon(
                      bookmarked ? Icons.bookmark : Icons.bookmark_border,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                quiz.question,
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 24),
              SectionCard(
                title: '선택지',
                icon: Icons.list_alt,
                child: Column(
                  children: List.generate(quiz.choices.length, (i) {
                    final selected = _selected == i;
                    Color? borderColor;
                    if (_submitted) {
                      if (i == quiz.correctIndex) {
                        borderColor = AppColors.success;
                      } else if (selected) {
                        borderColor = AppColors.error;
                      }
                    } else if (selected) {
                      borderColor = AppColors.electricBlue;
                    }

                    return Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Material(
                        color: AppColors.navyLight,
                        borderRadius: BorderRadius.circular(10),
                        child: InkWell(
                          onTap: _submitted
                              ? null
                              : () => setState(() => _selected = i),
                          borderRadius: BorderRadius.circular(10),
                          child: Container(
                            width: double.infinity,
                            padding: const EdgeInsets.all(14),
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(10),
                              border: Border.all(
                                color: borderColor ?? AppColors.border,
                                width: selected || borderColor != null
                                    ? 1.5
                                    : 1,
                              ),
                            ),
                            child: Text(
                              '${String.fromCharCode(65 + i)}. ${quiz.choices[i]}',
                            ),
                          ),
                        ),
                      ),
                    );
                  }),
                ),
              ),
              const SizedBox(height: 16),
              if (!_submitted)
                FilledButton(
                  onPressed: _selected == null
                      ? null
                      : () async {
                          setState(() => _submitted = true);
                          await appState.recordQuiz(
                            quiz.id,
                            _selected!,
                            _selected == quiz.correctIndex,
                          );
                        },
                  child: const Text('제출'),
                )
              else ...[
                SectionCard(
                  title: isCorrect ? '정답입니다' : '오답입니다',
                  icon: isCorrect ? Icons.check_circle : Icons.cancel_outlined,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '정답: ${String.fromCharCode(65 + quiz.correctIndex)}. ${quiz.choices[quiz.correctIndex]}',
                        style: TextStyle(
                          color: isCorrect
                              ? AppColors.success
                              : AppColors.textPrimary,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      const SizedBox(height: 12),
                      Text('해설', style: Theme.of(context).textTheme.titleSmall),
                      const SizedBox(height: 4),
                      Text(quiz.explanation),
                      if (!isCorrect && quiz.wrongReasons.isNotEmpty) ...[
                        const SizedBox(height: 12),
                        Text(
                          '오답 이유',
                          style: Theme.of(context).textTheme.titleSmall,
                        ),
                        const SizedBox(height: 4),
                        ...quiz.wrongReasons.map(
                          (r) => Padding(
                            padding: const EdgeInsets.only(bottom: 4),
                            child: Text('• $r'),
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    OutlinedButton.icon(
                      onPressed: _retry,
                      icon: const Icon(Icons.refresh),
                      label: const Text('다시 풀기'),
                    ),
                  ],
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
