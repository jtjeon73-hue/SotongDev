import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class BookmarksScreen extends StatelessWidget {
  const BookmarksScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final repo = ContentRepository.instance;
    final bookmarkedQuizIds = appState.bookmarks
        .where((id) => repo.quizById(id) != null)
        .toList();

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('즐겨찾기', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 24),
              SectionCard(
                title: '레슨',
                icon: Icons.bookmark,
                child: appState.bookmarkedLessons.isEmpty
                    ? const Text('즐겨찾기한 레슨이 없습니다')
                    : Column(
                        children: appState.bookmarkedLessons.map((l) {
                          return ListTile(
                            contentPadding: EdgeInsets.zero,
                            title: Text(l.title),
                            subtitle: Text(l.domain.label),
                            trailing: DifficultyBadge(
                              difficulty: l.difficulty,
                              compact: true,
                            ),
                            onTap: () => context.go('/lesson/${l.id}'),
                          );
                        }).toList(),
                      ),
              ),
              const SizedBox(height: 16),
              SectionCard(
                title: '퀴즈',
                icon: Icons.quiz,
                child: bookmarkedQuizIds.isEmpty
                    ? const Text('즐겨찾기한 퀴즈가 없습니다')
                    : Column(
                        children: bookmarkedQuizIds.map((id) {
                          final quiz = repo.quizById(id)!;
                          return ListTile(
                            contentPadding: EdgeInsets.zero,
                            title: Text(
                              quiz.question,
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                            ),
                            onTap: () => context.go('/quiz/$id'),
                          );
                        }).toList(),
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
