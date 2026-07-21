class RoadmapStep {
  const RoadmapStep({
    required this.lessonId,
    required this.required,
    this.note,
  });

  final String lessonId;
  final bool required;
  final String? note;
}

class LearningRoadmap {
  const LearningRoadmap({
    required this.id,
    required this.title,
    required this.description,
    required this.audience,
    required this.prerequisites,
    required this.estimatedWeeks,
    required this.steps,
    required this.projectIds,
    required this.checkItems,
  });

  final String id;
  final String title;
  final String description;
  final String audience;
  final List<String> prerequisites;
  final int estimatedWeeks;
  final List<RoadmapStep> steps;
  final List<String> projectIds;
  final List<String> checkItems;
}
