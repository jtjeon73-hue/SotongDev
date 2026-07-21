import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../widgets/section_card.dart';

class GlossaryScreen extends StatefulWidget {
  const GlossaryScreen({super.key});

  @override
  State<GlossaryScreen> createState() => _GlossaryScreenState();
}

class _GlossaryScreenState extends State<GlossaryScreen> {
  String _query = '';

  @override
  Widget build(BuildContext context) {
    final terms = ContentRepository.instance.searchTerms(_query);

    return Padding(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('용어집', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 16),
              TextField(
                decoration: const InputDecoration(
                  hintText: '용어 검색…',
                  prefixIcon: Icon(Icons.search),
                ),
                onChanged: (v) => setState(() => _query = v),
              ),
              const SizedBox(height: 16),
              Expanded(
                child: terms.isEmpty
                    ? const EmptyContentPlaceholder(
                        message: '등록된 용어가 없습니다.\n콘텐츠가 곧 추가됩니다.',
                        icon: Icons.menu_book_outlined,
                      )
                    : ListView.separated(
                        itemCount: terms.length,
                        separatorBuilder: (_, _) => const SizedBox(height: 12),
                        itemBuilder: (context, i) {
                          final term = terms[i];
                          return SectionCard(
                            title: term.term,
                            subtitle: term.domain.label,
                            icon: Icons.label_outline,
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(term.definition),
                                const SizedBox(height: 8),
                                Text(
                                  term.easyExplanation,
                                  style: Theme.of(context).textTheme.bodySmall
                                      ?.copyWith(
                                        color: AppColors.textSecondary,
                                      ),
                                ),
                                if (term.example != null) ...[
                                  const SizedBox(height: 8),
                                  Text(
                                    '예: ${term.example}',
                                    style: AppTheme.codeStyle(fontSize: 12),
                                  ),
                                ],
                                if (term.relatedLessonIds.isNotEmpty)
                                  TextButton(
                                    onPressed: () => context.go(
                                      '/lesson/${term.relatedLessonIds.first}',
                                    ),
                                    child: const Text('관련 레슨 보기'),
                                  ),
                              ],
                            ),
                          );
                        },
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
