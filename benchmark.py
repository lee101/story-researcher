"""Benchmark System for Story Generation and Research"""

import time
import json
import statistics
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import hashlib

from story_generator import FairyTaleGenerator, LOTRStoryGenerator, Story, StoryCache
from research_agent import ResearchAgent

@dataclass
class BenchmarkResult:
    """Result from a single benchmark run"""
    test_name: str
    duration: float
    success: bool
    metrics: Dict[str, Any]
    timestamp: str
    error: str = ""

@dataclass
class StoryQualityMetrics:
    """Metrics for evaluating story quality"""
    word_count: int
    unique_words: int
    vocabulary_richness: float  # unique/total ratio
    avg_sentence_length: float
    plot_coherence_score: float  # 0-1 based on plot point connections
    character_consistency: float  # 0-1 based on character mentions
    setting_consistency: float  # 0-1 based on setting descriptions

class StoryBenchmark:
    """Benchmark for story generation"""
    
    def __init__(self):
        self.fairy_gen = FairyTaleGenerator()
        self.lotr_gen = LOTRStoryGenerator()
        self.cache = StoryCache()
        self.results: List[BenchmarkResult] = []
    
    def _calculate_quality_metrics(self, story: Story) -> StoryQualityMetrics:
        """Calculate quality metrics for a story"""
        text = story.full_text
        words = text.split()
        word_count = len(words)
        unique_words = len(set(word.lower() for word in words))
        
        # Vocabulary richness
        vocab_richness = unique_words / word_count if word_count > 0 else 0
        
        # Sentence analysis
        sentences = text.replace('!', '.').replace('?', '.').split('.')
        sentences = [s.strip() for s in sentences if s.strip()]
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
        
        # Plot coherence (check if plot points reference each other)
        plot_coherence = self._calculate_plot_coherence(story.plot_points)
        
        # Character consistency (how often are characters mentioned)
        character_consistency = self._calculate_character_consistency(text, story.characters)
        
        # Setting consistency
        setting_consistency = self._calculate_setting_consistency(text, story.setting)
        
        return StoryQualityMetrics(
            word_count=word_count,
            unique_words=unique_words,
            vocabulary_richness=vocab_richness,
            avg_sentence_length=avg_sentence_length,
            plot_coherence_score=plot_coherence,
            character_consistency=character_consistency,
            setting_consistency=setting_consistency
        )
    
    def _calculate_plot_coherence(self, plot_points: List[str]) -> float:
        """Calculate how well plot points connect to each other"""
        if len(plot_points) < 2:
            return 1.0
        
        connections = 0
        for i in range(1, len(plot_points)):
            prev_words = set(plot_points[i-1].lower().split())
            curr_words = set(plot_points[i].lower().split())
            
            # Remove common words
            common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                          'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were'}
            prev_words -= common_words
            curr_words -= common_words
            
            # Check for shared words (indicating connection)
            shared = prev_words & curr_words
            if len(shared) > 2:  # At least 2 meaningful shared words
                connections += 1
        
        return connections / (len(plot_points) - 1)
    
    def _calculate_character_consistency(self, text: str, characters: List[str]) -> float:
        """Calculate how consistently characters appear in the story"""
        if not characters:
            return 1.0
        
        text_lower = text.lower()
        mentions = []
        
        for character in characters:
            # Count mentions of each character
            count = text_lower.count(character.lower())
            mentions.append(count)
        
        if not mentions or sum(mentions) == 0:
            return 0.0
        
        # Calculate standard deviation of mentions (lower is better)
        avg_mentions = sum(mentions) / len(mentions)
        if avg_mentions == 0:
            return 0.0
        
        std_dev = statistics.stdev(mentions) if len(mentions) > 1 else 0
        consistency = 1.0 - (std_dev / avg_mentions) if avg_mentions > 0 else 0
        
        return max(0, min(1, consistency))
    
    def _calculate_setting_consistency(self, text: str, setting: str) -> float:
        """Calculate how well the setting is maintained"""
        text_lower = text.lower()
        setting_words = set(setting.lower().split()) - {'a', 'an', 'the', 'in', 'at', 'of'}
        
        if not setting_words:
            return 1.0
        
        mentions = sum(1 for word in setting_words if word in text_lower)
        return min(1.0, mentions / len(setting_words))
    
    def benchmark_fairy_tales(self, num_stories: int = 10) -> Dict[str, Any]:
        """Benchmark fairy tale generation"""
        print(f"\n[Benchmark] Generating {num_stories} fairy tales...")
        
        start_time = time.time()
        stories = []
        metrics_list = []
        generation_times = []
        
        for i in range(num_stories):
            gen_start = time.time()
            story = self.fairy_gen.generate()
            gen_time = time.time() - gen_start
            
            stories.append(story)
            generation_times.append(gen_time)
            
            # Calculate metrics
            metrics = self._calculate_quality_metrics(story)
            metrics_list.append(metrics)
            
            # Cache the story
            self.cache.save_story(story)
            
            print(f"  Generated story {i+1}: {story.title} ({gen_time:.2f}s)")
        
        total_time = time.time() - start_time
        
        # Aggregate metrics
        avg_metrics = {
            'avg_word_count': statistics.mean(m.word_count for m in metrics_list),
            'avg_unique_words': statistics.mean(m.unique_words for m in metrics_list),
            'avg_vocab_richness': statistics.mean(m.vocabulary_richness for m in metrics_list),
            'avg_sentence_length': statistics.mean(m.avg_sentence_length for m in metrics_list),
            'avg_plot_coherence': statistics.mean(m.plot_coherence_score for m in metrics_list),
            'avg_character_consistency': statistics.mean(m.character_consistency for m in metrics_list),
            'avg_setting_consistency': statistics.mean(m.setting_consistency for m in metrics_list),
            'avg_generation_time': statistics.mean(generation_times),
            'total_time': total_time,
            'stories_per_second': num_stories / total_time
        }
        
        result = BenchmarkResult(
            test_name="fairy_tale_generation",
            duration=total_time,
            success=True,
            metrics=avg_metrics,
            timestamp=datetime.now().isoformat()
        )
        
        self.results.append(result)
        return avg_metrics
    
    def benchmark_lotr_stories(self, num_stories: int = 10) -> Dict[str, Any]:
        """Benchmark LOTR story generation"""
        print(f"\n[Benchmark] Generating {num_stories} LOTR stories...")
        
        start_time = time.time()
        stories = []
        metrics_list = []
        generation_times = []
        
        for i in range(num_stories):
            gen_start = time.time()
            story = self.lotr_gen.generate()
            gen_time = time.time() - gen_start
            
            stories.append(story)
            generation_times.append(gen_time)
            
            # Calculate metrics
            metrics = self._calculate_quality_metrics(story)
            metrics_list.append(metrics)
            
            # Cache the story
            self.cache.save_story(story)
            
            print(f"  Generated story {i+1}: {story.title} ({gen_time:.2f}s)")
        
        total_time = time.time() - start_time
        
        # Aggregate metrics
        avg_metrics = {
            'avg_word_count': statistics.mean(m.word_count for m in metrics_list),
            'avg_unique_words': statistics.mean(m.unique_words for m in metrics_list),
            'avg_vocab_richness': statistics.mean(m.vocabulary_richness for m in metrics_list),
            'avg_sentence_length': statistics.mean(m.avg_sentence_length for m in metrics_list),
            'avg_plot_coherence': statistics.mean(m.plot_coherence_score for m in metrics_list),
            'avg_character_consistency': statistics.mean(m.character_consistency for m in metrics_list),
            'avg_setting_consistency': statistics.mean(m.setting_consistency for m in metrics_list),
            'avg_generation_time': statistics.mean(generation_times),
            'total_time': total_time,
            'stories_per_second': num_stories / total_time
        }
        
        result = BenchmarkResult(
            test_name="lotr_story_generation",
            duration=total_time,
            success=True,
            metrics=avg_metrics,
            timestamp=datetime.now().isoformat()
        )
        
        self.results.append(result)
        return avg_metrics

class ResearchBenchmark:
    """Benchmark for research agent"""
    
    def __init__(self):
        self.agent = ResearchAgent()
        self.results: List[BenchmarkResult] = []
        
        self.test_queries = [
            {
                'query': 'best programming language for beginners',
                'terms': ['python', 'javascript', 'java', 'scratch', 'learning']
            },
            {
                'query': 'strongest faction lord of the rings',
                'terms': ['gondor', 'rohan', 'elves', 'mordor', 'isengard']
            },
            {
                'query': 'most popular fairy tale characters',
                'terms': ['cinderella', 'snow white', 'rapunzel', 'sleeping beauty', 'little mermaid']
            },
            {
                'query': 'best strategy games 2024',
                'terms': ['strategy', 'game', 'rts', 'turn-based', 'tactics']
            }
        ]
    
    def benchmark_searches(self, max_steps: int = 3) -> Dict[str, Any]:
        """Benchmark research searches"""
        print(f"\n[Benchmark] Running research agent benchmarks...")
        
        total_start = time.time()
        search_times = []
        confidence_scores = []
        steps_taken = []
        cache_hits = 0
        total_searches = 0
        
        for test_case in self.test_queries:
            print(f"\n  Testing: {test_case['query']}")
            
            search_start = time.time()
            result = self.agent.research_with_chain(
                initial_query=test_case['query'],
                target_terms=test_case['terms'],
                max_steps=max_steps
            )
            search_time = time.time() - search_start
            
            search_times.append(search_time)
            steps_taken.append(result['total_steps'])
            
            if result['best_result']:
                confidence_scores.append(result['best_result']['analysis']['confidence'])
            else:
                confidence_scores.append(0.0)
            
            # Count cache usage
            for step in result['reasoning_chain']:
                total_searches += 1
                if '[Cache Hit]' in step['result_summary']:
                    cache_hits += 1
            
            print(f"    Time: {search_time:.2f}s, Steps: {result['total_steps']}, "
                  f"Confidence: {confidence_scores[-1]:.2f}")
        
        total_time = time.time() - total_start
        
        metrics = {
            'avg_search_time': statistics.mean(search_times),
            'avg_confidence': statistics.mean(confidence_scores),
            'avg_steps': statistics.mean(steps_taken),
            'cache_hit_rate': cache_hits / total_searches if total_searches > 0 else 0,
            'total_time': total_time,
            'queries_tested': len(self.test_queries)
        }
        
        result = BenchmarkResult(
            test_name="research_agent",
            duration=total_time,
            success=True,
            metrics=metrics,
            timestamp=datetime.now().isoformat()
        )
        
        self.results.append(result)
        return metrics
    
    def benchmark_cache_performance(self) -> Dict[str, Any]:
        """Benchmark cache performance"""
        print("\n[Benchmark] Testing cache performance...")
        
        # Test query that should be cached
        test_query = "cache performance test query"
        test_terms = ["performance", "speed", "efficiency"]
        
        # First search (no cache)
        start = time.time()
        result1 = self.agent.research_with_chain(test_query, test_terms, max_steps=2)
        no_cache_time = time.time() - start
        
        # Second search (with cache)
        start = time.time()
        result2 = self.agent.research_with_chain(test_query, test_terms, max_steps=2)
        cache_time = time.time() - start
        
        speedup = no_cache_time / cache_time if cache_time > 0 else 0
        
        metrics = {
            'no_cache_time': no_cache_time,
            'cache_time': cache_time,
            'speedup_factor': speedup,
            'cache_effective': cache_time < no_cache_time
        }
        
        print(f"  No cache: {no_cache_time:.2f}s")
        print(f"  With cache: {cache_time:.2f}s")
        print(f"  Speedup: {speedup:.2f}x")
        
        return metrics

class BenchmarkRunner:
    """Main benchmark runner"""
    
    def __init__(self, results_dir: str = "benchmark_results"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)
        self.story_benchmark = StoryBenchmark()
        self.research_benchmark = ResearchBenchmark()
    
    def run_all_benchmarks(self) -> Dict[str, Any]:
        """Run all benchmarks"""
        print("=" * 60)
        print("Running Complete Benchmark Suite")
        print("=" * 60)
        
        all_results = {}
        
        # Story generation benchmarks
        print("\n### Story Generation Benchmarks ###")
        all_results['fairy_tales'] = self.story_benchmark.benchmark_fairy_tales(num_stories=5)
        all_results['lotr_stories'] = self.story_benchmark.benchmark_lotr_stories(num_stories=5)
        
        # Research agent benchmarks
        print("\n### Research Agent Benchmarks ###")
        all_results['research'] = self.research_benchmark.benchmark_searches(max_steps=3)
        all_results['cache'] = self.research_benchmark.benchmark_cache_performance()
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.results_dir / f"benchmark_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(all_results, f, indent=2)
        
        print(f"\n[Results] Saved to {results_file}")
        
        # Print summary
        self._print_summary(all_results)
        
        return all_results
    
    def _print_summary(self, results: Dict[str, Any]):
        """Print benchmark summary"""
        print("\n" + "=" * 60)
        print("BENCHMARK SUMMARY")
        print("=" * 60)
        
        print("\n📚 Story Generation:")
        print(f"  Fairy Tales:")
        print(f"    - Avg generation time: {results['fairy_tales']['avg_generation_time']:.3f}s")
        print(f"    - Avg word count: {results['fairy_tales']['avg_word_count']:.0f}")
        print(f"    - Plot coherence: {results['fairy_tales']['avg_plot_coherence']:.2%}")
        print(f"    - Character consistency: {results['fairy_tales']['avg_character_consistency']:.2%}")
        
        print(f"  LOTR Stories:")
        print(f"    - Avg generation time: {results['lotr_stories']['avg_generation_time']:.3f}s")
        print(f"    - Avg word count: {results['lotr_stories']['avg_word_count']:.0f}")
        print(f"    - Plot coherence: {results['lotr_stories']['avg_plot_coherence']:.2%}")
        print(f"    - Setting consistency: {results['lotr_stories']['avg_setting_consistency']:.2%}")
        
        print("\n🔍 Research Agent:")
        print(f"  - Avg search time: {results['research']['avg_search_time']:.2f}s")
        print(f"  - Avg confidence: {results['research']['avg_confidence']:.2%}")
        print(f"  - Cache hit rate: {results['research']['cache_hit_rate']:.2%}")
        print(f"  - Cache speedup: {results['cache']['speedup_factor']:.2f}x")

if __name__ == "__main__":
    runner = BenchmarkRunner()
    results = runner.run_all_benchmarks()