import 'package:go_router/go_router.dart';

import '../models/enums.dart';
import '../screens/bookmarks_screen.dart';
import '../screens/compare_screen.dart';
import '../screens/dashboard_screen.dart';
import '../screens/domain_screen.dart';
import '../screens/glossary_screen.dart';
import '../screens/lesson_screen.dart';
import '../screens/progress_screen.dart';
import '../screens/project_screen.dart';
import '../screens/quiz_screen.dart';
import '../screens/quizzes_screen.dart';
import '../screens/roadmap_screen.dart';
import '../screens/search_screen.dart';
import '../screens/settings_screen.dart';
import '../screens/today_screen.dart';
import '../widgets/app_shell.dart';

GoRouter createAppRouter() {
  return GoRouter(
    initialLocation: '/',
    routes: [
      ShellRoute(
        builder: (context, state, child) => AppShell(child: child),
        routes: [
          GoRoute(
            path: '/',
            builder: (context, state) => const DashboardScreen(),
          ),
          GoRoute(
            path: '/roadmap',
            builder: (context, state) => const RoadmapScreen(),
          ),
          GoRoute(
            path: '/progress',
            builder: (context, state) => const ProgressScreen(),
          ),
          GoRoute(
            path: '/today',
            builder: (context, state) => const TodayScreen(),
          ),
          GoRoute(
            path: '/bookmarks',
            builder: (context, state) => const BookmarksScreen(),
          ),
          GoRoute(
            path: '/quizzes',
            builder: (context, state) => const QuizzesScreen(),
          ),
          GoRoute(
            path: '/glossary',
            builder: (context, state) => const GlossaryScreen(),
          ),
          GoRoute(
            path: '/search',
            builder: (context, state) {
              final q = state.uri.queryParameters['q'] ?? '';
              return SearchScreen(initialQuery: q);
            },
          ),
          GoRoute(
            path: '/lesson/:id',
            builder: (context, state) =>
                LessonScreen(lessonId: state.pathParameters['id']!),
          ),
          GoRoute(
            path: '/quiz/:id',
            builder: (context, state) =>
                QuizScreen(quizId: state.pathParameters['id']!),
          ),
          GoRoute(
            path: '/domain/:domain',
            builder: (context, state) {
              final domainName = state.pathParameters['domain']!;
              final domain = ContentDomain.values.firstWhere(
                (d) => d.name == domainName,
                orElse: () => ContentDomain.learning,
              );
              return DomainScreen(domain: domain);
            },
          ),
          GoRoute(
            path: '/menu/:id',
            builder: (context, state) {
              final menuId = state.pathParameters['id']!;
              return DomainScreen(menuId: menuId);
            },
          ),
          GoRoute(
            path: '/project/:id',
            builder: (context, state) =>
                ProjectScreen(projectId: state.pathParameters['id']!),
          ),
          GoRoute(
            path: '/compare/python-dart',
            builder: (context, state) => const CompareScreen(),
          ),
          GoRoute(
            path: '/settings',
            builder: (context, state) => const SettingsScreen(),
          ),
        ],
      ),
    ],
  );
}
