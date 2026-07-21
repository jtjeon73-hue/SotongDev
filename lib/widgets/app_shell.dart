import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../data/menu_catalog.dart';
import '../models/menu.dart';
import '../providers/app_state.dart';
import '../theme/app_theme.dart';

class AppShell extends StatefulWidget {
  const AppShell({super.key, required this.child});

  final Widget child;

  @override
  State<AppShell> createState() => _AppShellState();
}

class _AppShellState extends State<AppShell> {
  final _searchController = TextEditingController();
  final Set<String> _expandedGroups = {};

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  bool get _isMobile => MediaQuery.sizeOf(context).width < 768;

  bool get _isTablet {
    final w = MediaQuery.sizeOf(context).width;
    return w >= 768 && w < 1100;
  }

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final location = GoRouterState.of(context).uri.toString();

    if (_isMobile) {
      return Scaffold(
        appBar: _buildTopBar(context, appState, showMenu: true),
        drawer: Drawer(
          child: _Sidebar(narrow: false, expanded: _expandedGroups),
        ),
        body: widget.child,
        bottomNavigationBar: _MobileBottomNav(location: location),
      );
    }

    final collapsed = appState.sidebarCollapsed || _isTablet;
    return Scaffold(
      body: Row(
        children: [
          _Sidebar(
            narrow: collapsed,
            expanded: _expandedGroups,
            width: collapsed ? 72 : (_isTablet ? 220 : 280),
          ),
          Expanded(
            child: Column(
              children: [
                _buildTopBar(context, appState, showMenu: false),
                Expanded(child: widget.child),
              ],
            ),
          ),
        ],
      ),
    );
  }

  PreferredSizeWidget _buildTopBar(
    BuildContext context,
    AppState appState, {
    required bool showMenu,
  }) {
    return AppBar(
      leading: showMenu
          ? null
          : IconButton(
              tooltip: appState.sidebarCollapsed ? '사이드바 펼치기' : '사이드바 접기',
              icon: Icon(
                appState.sidebarCollapsed ? Icons.menu_open : Icons.menu,
              ),
              onPressed: () => appState.toggleSidebarCollapsed(),
            ),
      title: SizedBox(
        height: 40,
        child: TextField(
          controller: _searchController,
          onSubmitted: (q) {
            context.read<AppState>().setSearchQuery(q);
            context.go('/search?q=${Uri.encodeComponent(q)}');
          },
          decoration: InputDecoration(
            hintText: '레슨, 퀴즈, 용어 검색…',
            prefixIcon: const Icon(Icons.search, size: 20),
            suffixIcon: _searchController.text.isNotEmpty
                ? IconButton(
                    icon: const Icon(Icons.clear, size: 18),
                    onPressed: () {
                      _searchController.clear();
                      context.read<AppState>().setSearchQuery('');
                    },
                  )
                : null,
            isDense: true,
            contentPadding: EdgeInsets.zero,
          ),
        ),
      ),
      actions: [
        IconButton(
          tooltip: '설정',
          icon: const Icon(Icons.settings_outlined),
          onPressed: () => context.go('/settings'),
        ),
        const SizedBox(width: 8),
      ],
    );
  }
}

class _Sidebar extends StatelessWidget {
  const _Sidebar({
    required this.narrow,
    required this.expanded,
    this.width = 280,
  });

  final bool narrow;
  final Set<String> expanded;
  final double width;

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();

    return Material(
      color: AppColors.sidebarBg,
      child: SizedBox(
        width: width,
        child: Column(
          children: [
            _BrandHeader(narrow: narrow),
            if (!narrow) ...[
              _QuickNav(narrow: narrow),
              Padding(
                padding: const EdgeInsets.fromLTRB(12, 0, 12, 8),
                child: Text(
                  '개발자·프로그래머 전문 학습 플랫폼',
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: AppColors.textMuted,
                    fontSize: 11,
                  ),
                ),
              ),
            ],
            if (appState.bookmarkedLessons.isNotEmpty && !narrow)
              _SidebarSection(
                title: '즐겨찾기',
                child: Column(
                  children: appState.bookmarkedLessons.take(5).map((l) {
                    return _SidebarLink(
                      narrow: narrow,
                      label: l.title,
                      route: '/lesson/${l.id}',
                      icon: Icons.bookmark,
                    );
                  }).toList(),
                ),
              ),
            if (appState.recentLessonObjects.isNotEmpty && !narrow)
              _SidebarSection(
                title: '최근 학습',
                child: Column(
                  children: appState.recentLessonObjects.take(5).map((l) {
                    return _SidebarLink(
                      narrow: narrow,
                      label: l.title,
                      route: '/lesson/${l.id}',
                      icon: Icons.history,
                    );
                  }).toList(),
                ),
              ),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.only(bottom: 16),
                children: [
                  for (final group in menuCatalog)
                    _MenuGroupTile(
                      group: group,
                      narrow: narrow,
                      initiallyExpanded: expanded.contains(group.id),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _QuickNav extends StatelessWidget {
  const _QuickNav({required this.narrow});

  final bool narrow;

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final continueLesson = appState.continueLesson;

    return Padding(
      padding: const EdgeInsets.fromLTRB(8, 0, 8, 4),
      child: Column(
        children: [
          _SidebarLink(
            narrow: narrow,
            label: '전체 검색',
            route: '/search',
            icon: Icons.search,
          ),
          if (continueLesson != null)
            _SidebarLink(
              narrow: narrow,
              label: '학습 이어하기',
              route: '/lesson/${continueLesson.id}',
              icon: Icons.play_circle_outline,
            ),
          _SidebarLink(
            narrow: narrow,
            label: '최근 학습',
            route: '/progress',
            icon: Icons.history,
          ),
          _SidebarLink(
            narrow: narrow,
            label: '북마크',
            route: '/bookmarks',
            icon: Icons.bookmark_outline,
          ),
        ],
      ),
    );
  }
}

class _BrandHeader extends StatelessWidget {
  const _BrandHeader({required this.narrow});

  final bool narrow;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: () => context.go('/'),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Image.asset(
              'assets/icons/logo-192.png',
              width: narrow ? 36 : 40,
              height: narrow ? 36 : 40,
            ),
            if (!narrow) ...[
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'SotongDev',
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w800,
                        color: AppColors.white,
                      ),
                    ),
                    Text(
                      'Developer Learning',
                      style: Theme.of(context).textTheme.labelSmall?.copyWith(
                        color: AppColors.electricBlue,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _SidebarSection extends StatelessWidget {
  const _SidebarSection({required this.title, required this.child});

  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: Theme.of(context).textTheme.labelSmall?.copyWith(
              color: AppColors.textMuted,
              letterSpacing: 0.8,
            ),
          ),
          const SizedBox(height: 4),
          child,
        ],
      ),
    );
  }
}

class _SidebarLink extends StatelessWidget {
  const _SidebarLink({
    required this.narrow,
    required this.label,
    required this.route,
    required this.icon,
  });

  final bool narrow;
  final String label;
  final String route;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return ListTile(
      dense: true,
      visualDensity: VisualDensity.compact,
      leading: Icon(icon, size: 18, color: AppColors.teal),
      title: narrow
          ? null
          : Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(context).textTheme.bodySmall,
            ),
      onTap: () => context.go(route),
    );
  }
}

class _MenuGroupTile extends StatefulWidget {
  const _MenuGroupTile({
    required this.group,
    required this.narrow,
    this.initiallyExpanded = false,
  });

  final MenuGroup group;
  final bool narrow;
  final bool initiallyExpanded;

  @override
  State<_MenuGroupTile> createState() => _MenuGroupTileState();
}

class _MenuGroupTileState extends State<_MenuGroupTile> {
  late bool _open = widget.initiallyExpanded;

  @override
  Widget build(BuildContext context) {
    if (widget.narrow) {
      return PopupMenuButton<MenuItem>(
        tooltip: widget.group.title,
        icon: const Icon(Icons.folder_outlined, color: AppColors.textSecondary),
        itemBuilder: (context) => widget.group.items
            .map(
              (item) => PopupMenuItem(
                value: item,
                child: Text('${item.number}. ${item.title}'),
              ),
            )
            .toList(),
        onSelected: (item) => context.go(item.route),
      );
    }

    return Theme(
      data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
      child: ExpansionTile(
        initiallyExpanded: _open,
        onExpansionChanged: (v) => setState(() => _open = v),
        tilePadding: const EdgeInsets.symmetric(horizontal: 12),
        childrenPadding: EdgeInsets.zero,
        title: Text(
          widget.group.title,
          style: Theme.of(
            context,
          ).textTheme.labelLarge?.copyWith(color: AppColors.textSecondary),
        ),
        children: widget.group.items.map((item) {
          return ListTile(
            dense: true,
            visualDensity: VisualDensity.compact,
            contentPadding: const EdgeInsets.only(left: 28, right: 12),
            title: Text(
              '${item.number.toString().padLeft(2, '0')}. ${item.title}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            onTap: () => context.go(item.route),
          );
        }).toList(),
      ),
    );
  }
}

class _MobileBottomNav extends StatelessWidget {
  const _MobileBottomNav({required this.location});

  final String location;

  int _indexForLocation() {
    if (location.startsWith('/roadmap')) return 1;
    if (location.startsWith('/quizzes') || location.startsWith('/quiz/')) {
      return 2;
    }
    if (location.startsWith('/search')) return 3;
    if (location.startsWith('/progress')) return 4;
    return 0;
  }

  @override
  Widget build(BuildContext context) {
    return BottomNavigationBar(
      currentIndex: _indexForLocation(),
      onTap: (i) {
        switch (i) {
          case 0:
            context.go('/');
          case 1:
            context.go('/roadmap');
          case 2:
            context.go('/quizzes');
          case 3:
            context.go('/search');
          case 4:
            context.go('/progress');
        }
      },
      items: const [
        BottomNavigationBarItem(icon: Icon(Icons.home_outlined), label: '홈'),
        BottomNavigationBarItem(icon: Icon(Icons.map_outlined), label: '로드맵'),
        BottomNavigationBarItem(icon: Icon(Icons.quiz_outlined), label: '퀴즈'),
        BottomNavigationBarItem(icon: Icon(Icons.search), label: '검색'),
        BottomNavigationBarItem(icon: Icon(Icons.timeline), label: '진도'),
      ],
    );
  }
}
