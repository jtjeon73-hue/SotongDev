import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../data/menu_catalog.dart';
import '../models/menu.dart';
import '../providers/app_state.dart';
import '../theme/app_theme.dart';
import '../theme/responsive.dart';

class AppShell extends StatefulWidget {
  const AppShell({super.key, required this.child});

  final Widget child;

  @override
  State<AppShell> createState() => _AppShellState();
}

class _AppShellState extends State<AppShell> {
  final _searchController = TextEditingController();
  final _bodyScrollController = ScrollController();
  final Set<String> _expandedGroups = {};
  String? _lastLocation;

  @override
  void dispose() {
    _searchController.dispose();
    _bodyScrollController.dispose();
    super.dispose();
  }

  void _scrollBodyToTop() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      if (_bodyScrollController.hasClients) {
        _bodyScrollController.jumpTo(0);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final location = GoRouterState.of(context).uri.toString();
    final width = MediaQuery.sizeOf(context).width;
    final isMobile = width < Breakpoints.mobile;
    final isTablet = width >= Breakpoints.mobile && width < Breakpoints.tablet;

    if (_lastLocation != location) {
      _lastLocation = location;
      _scrollBodyToTop();
    }

    // Rebuild body on route change so local scrollables remount at top.
    final body = KeyedSubtree(key: ValueKey(location), child: widget.child);

    if (isMobile) {
      return Scaffold(
        appBar: _buildMobileAppBar(context),
        drawer: Drawer(
          width: (width * 0.86).clamp(260.0, 320.0),
          child: _Sidebar(
            narrow: false,
            expanded: _expandedGroups,
            compactBrand: true,
            closeOnNavigate: true,
          ),
        ),
        // Single primary vertical scroll ownership for page content.
        body: PrimaryScrollController(
          controller: _bodyScrollController,
          child: SafeArea(child: body),
        ),
        bottomNavigationBar: _MobileBottomNav(location: location),
      );
    }

    final collapsed = appState.sidebarCollapsed || isTablet;
    return Scaffold(
      body: Row(
        children: [
          _Sidebar(
            narrow: collapsed,
            expanded: _expandedGroups,
            width: collapsed ? 72 : (isTablet ? 220 : 280),
            compactBrand: false,
            closeOnNavigate: false,
          ),
          Expanded(
            child: Column(
              children: [
                _buildDesktopAppBar(context, appState),
                Expanded(child: body),
              ],
            ),
          ),
        ],
      ),
    );
  }

  PreferredSizeWidget _buildMobileAppBar(BuildContext context) {
    return AppBar(
      toolbarHeight: 52,
      centerTitle: false,
      titleSpacing: 0,
      title: InkWell(
        onTap: () => context.go('/'),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Image.asset('assets/icons/logo-192.png', width: 28, height: 28),
            const SizedBox(width: 8),
            Text(
              'SotongDev',
              maxLines: 1,
              softWrap: false,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(
                context,
              ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800),
            ),
          ],
        ),
      ),
      actions: [
        IconButton(
          tooltip: '검색',
          icon: const Icon(Icons.search, size: 22),
          onPressed: () => context.go('/search'),
        ),
        IconButton(
          tooltip: '설정',
          icon: const Icon(Icons.settings_outlined, size: 22),
          onPressed: () => context.go('/settings'),
        ),
      ],
    );
  }

  PreferredSizeWidget _buildDesktopAppBar(
    BuildContext context,
    AppState appState,
  ) {
    return AppBar(
      leading: IconButton(
        tooltip: appState.sidebarCollapsed ? '사이드바 펼치기' : '사이드바 접기',
        icon: Icon(appState.sidebarCollapsed ? Icons.menu_open : Icons.menu),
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
    required this.compactBrand,
    required this.closeOnNavigate,
    this.width = 280,
  });

  final bool narrow;
  final Set<String> expanded;
  final bool compactBrand;
  final bool closeOnNavigate;
  final double width;

  void _go(BuildContext context, String route) {
    if (closeOnNavigate) {
      navigateFromMenu(context, route);
    } else {
      context.go(route);
    }
  }

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();

    return Material(
      color: AppColors.sidebarBg,
      child: SizedBox(
        width: width,
        child: Column(
          children: [
            _BrandHeader(
              narrow: narrow,
              compact: compactBrand,
              onTap: () => _go(context, '/'),
            ),
            if (!narrow && !compactBrand) ...[
              _QuickNav(narrow: narrow, onNavigate: (r) => _go(context, r)),
              Padding(
                padding: const EdgeInsets.fromLTRB(12, 0, 12, 8),
                child: Text(
                  '개발자·프로그래머 전문 학습 플랫폼',
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: AppColors.textMuted,
                    fontSize: 11,
                  ),
                ),
              ),
            ],
            if (!narrow && compactBrand)
              _QuickNav(narrow: narrow, onNavigate: (r) => _go(context, r)),
            if (appState.bookmarkedLessons.isNotEmpty && !narrow)
              _SidebarSection(
                title: '즐겨찾기',
                child: Column(
                  children: appState.bookmarkedLessons.take(5).map((l) {
                    return _SidebarLink(
                      narrow: narrow,
                      label: l.title,
                      icon: Icons.bookmark,
                      onTap: () => _go(context, '/lesson/${l.id}'),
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
                      icon: Icons.history,
                      onTap: () => _go(context, '/lesson/${l.id}'),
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
                      onNavigate: (route) => _go(context, route),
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
  const _QuickNav({required this.narrow, required this.onNavigate});

  final bool narrow;
  final ValueChanged<String> onNavigate;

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
            icon: Icons.search,
            onTap: () => onNavigate('/search'),
          ),
          if (continueLesson != null)
            _SidebarLink(
              narrow: narrow,
              label: '학습 이어하기',
              icon: Icons.play_circle_outline,
              onTap: () => onNavigate('/lesson/${continueLesson.id}'),
            ),
          _SidebarLink(
            narrow: narrow,
            label: '최근 학습',
            icon: Icons.history,
            onTap: () => onNavigate('/progress'),
          ),
          _SidebarLink(
            narrow: narrow,
            label: '북마크',
            icon: Icons.bookmark_outline,
            onTap: () => onNavigate('/bookmarks'),
          ),
        ],
      ),
    );
  }
}

class _BrandHeader extends StatelessWidget {
  const _BrandHeader({
    required this.narrow,
    required this.compact,
    required this.onTap,
  });

  final bool narrow;
  final bool compact;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      child: Padding(
        padding: EdgeInsets.all(compact ? 12 : 16),
        child: Row(
          children: [
            Image.asset(
              'assets/icons/logo-192.png',
              width: narrow || compact ? 32 : 40,
              height: narrow || compact ? 32 : 40,
            ),
            if (!narrow) ...[
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'SotongDev',
                      maxLines: 1,
                      softWrap: false,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w800,
                        color: AppColors.white,
                      ),
                    ),
                    if (!compact)
                      Text(
                        'Developer Learning',
                        maxLines: 1,
                        softWrap: false,
                        overflow: TextOverflow.ellipsis,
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
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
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
    required this.icon,
    required this.onTap,
  });

  final bool narrow;
  final String label;
  final IconData icon;
  final VoidCallback onTap;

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
              softWrap: false,
              style: Theme.of(context).textTheme.bodySmall,
            ),
      onTap: onTap,
    );
  }
}

class _MenuGroupTile extends StatefulWidget {
  const _MenuGroupTile({
    required this.group,
    required this.narrow,
    required this.onNavigate,
    this.initiallyExpanded = false,
  });

  final MenuGroup group;
  final bool narrow;
  final bool initiallyExpanded;
  final ValueChanged<String> onNavigate;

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
                child: Text(
                  '${item.number}. ${item.title}',
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
            )
            .toList(),
        onSelected: (item) => widget.onNavigate(item.route),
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
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          softWrap: false,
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
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: Theme.of(context).textTheme.bodySmall,
            ),
            onTap: () => widget.onNavigate(item.route),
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
