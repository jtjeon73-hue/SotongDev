import 'enums.dart';

class GlossaryTerm {
  const GlossaryTerm({
    required this.id,
    required this.term,
    required this.definition,
    required this.easyExplanation,
    required this.domain,
    required this.relatedLessonIds,
    required this.relatedTermIds,
    required this.tags,
    this.example,
  });

  final String id;
  final String term;
  final String definition;
  final String easyExplanation;
  final ContentDomain domain;
  final List<String> relatedLessonIds;
  final List<String> relatedTermIds;
  final List<String> tags;
  final String? example;
}

class CommandShortcut {
  const CommandShortcut({
    required this.id,
    required this.title,
    required this.category,
    required this.platform,
    required this.command,
    required this.description,
    required this.tags,
    this.isShortcut = false,
  });

  final String id;
  final String title;
  final String category;
  final String platform;
  final String command;
  final String description;
  final List<String> tags;
  final bool isShortcut;
}
