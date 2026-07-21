import '../models/glossary.dart';
import '../models/lesson.dart';
import '../models/quiz.dart';
import '../models/roadmap.dart';
import 'fundamentals/lessons.dart';
import 'python/lessons.dart';
import 'dart/lessons.dart';
import 'flutter/lessons.dart';
import 'tools/lessons.dart';
import 'practical/lessons.dart';
import 'senior/lessons.dart';
import 'ai/lessons.dart';
import 'projects/lessons.dart';
import 'quizzes/all_quizzes.dart';
import 'glossary/all_terms.dart';
import 'commands/all_commands.dart';
import 'roadmaps/all_roadmaps.dart';

final List<Lesson> allLessons = [
  ...fundamentalsLessons,
  ...pythonLessons,
  ...dartLessons,
  ...flutterLessons,
  ...toolsLessons,
  ...practicalLessons,
  ...seniorLessons,
  ...aiLessons,
  ...projectsLessons,
];
final List<QuizQuestion> allQuizzes = allQuizQuestions;
final List<GlossaryTerm> allTerms = allGlossaryTerms;
final List<CommandShortcut> allCommands = allCommandShortcuts;
final List<LearningRoadmap> allRoadmaps = allLearningRoadmaps;
