class MenuItem {
  const MenuItem({
    required this.id,
    required this.number,
    required this.title,
    required this.route,
    this.lessonPrefix,
    this.icon,
  });

  final String id;
  final int number;
  final String title;
  final String route;
  final String? lessonPrefix;
  final String? icon;
}

class MenuGroup {
  const MenuGroup({required this.id, required this.title, required this.items});

  final String id;
  final String title;
  final List<MenuItem> items;
}
