from services.normalizer.normalizer import normalizer_service
from services.classifier.classifier import classifier_service
from services.profiler.profiler import profiler_service
from services.retriever.retriever import retriever_service
from services.rewriter.rewriter import rewriter_service
from services.harmonizer.harmonizer import harmonizer_service
from services.polisher.polisher import polisher_service
from utils.readability_optimizer import readability_optimizer
from infrastructure.logging import logger
import time
import re

class OrchestratorService:
    async def humanize(self, text: str) -> dict:
        """
        Executes the full humanization pipeline with Length Guardrails and Readability Optimization.
        """
        start_time = time.time()
        logger.info("Starting humanization pipeline...")
        
        # 1. Normalize
        normalized_text = normalizer_service.normalize(text)
        
        # 2. Profile (Analyze input style)
        profile_stats = profiler_service.analyze(normalized_text)
        input_wc = profile_stats.get("word_count", 0)
        
        # 3. Classify Tone
        tone = classifier_service.classify(normalized_text)
        
        # 4. Retrieve Style Context (RAG)
        context_chunks = retriever_service.retrieve_style_context(normalized_text)
        
        # 5. Rewrite (Async/Parallel)
        rewritten_text = await rewriter_service.rewrite_parallel(normalized_text, context_chunks, tone)
        
        # 6. Harmonize (Smooth transitions)
        harmonized_text = harmonizer_service.harmonize(rewritten_text)
        
        # 7. Polish (Includes Deterministic Transformations)
        polished_text = polisher_service.polish(harmonized_text)
        
        # 8. Readability Optimization (Targeting Student Level)
        final_text = readability_optimizer.optimize_readability(polished_text)
        
        # 9. GLOBAL SANITIZATION & Length Guardrail
        # Handle problematic sequences (Preserving em-dashes for bypass)
        replacement_map = {
            "!!": "!", "??": "?", "....": "...", " .": "."
        }
        for char, replacement in replacement_map.items():
            final_text = final_text.replace(char, replacement)
            
        # Strip Markdown bolding but keep asterisks if they are at start of line (bullets)
        lines = final_text.split('\n')
        sanitized_lines = []
        for line in lines:
            if not line.strip():
                sanitized_lines.append("")
                continue
                
            # Protect bullet points and numbered lists
            if re.match(r'^\s*([-*•]|\d+\.|\w\.)', line):
                marker_match = re.match(r'^(\s*([-*•]|\d+\.|\w\.)\s+)(.*)$', line)
                if marker_match:
                    marker = marker_match.group(1)
                    content = marker_match.group(3).replace("*", "").replace("_", "")
                    
                    # RELAXED: Don't force capitalize list items if they are already lowercase
                    # (The polisher handles the logic now)
                    line = f"{marker}{content}"
            else:
                line = line.replace("*", "").replace("_", "")
            
            # Punctuation cleanup - Preserving spaces for bypass style
            line = re.sub(r',\s*,', ',', line)
            
            # Ensure single spaces but keep trailing spaces if they were intended for bypass
            line = re.sub(r'[ \t]+', ' ', line).strip()
            
            # RELAXED: Capitalization logic
            # Only force capitalize if it's definitely a sentence start and not a bypass marker
            if line and line[0].islower():
                # List of markers that SHOULD stay lowercase
                if not any(line.startswith(m) for m in ['wordPress', 'iPhone', 'android']):
                    # Check if it was a list item (already handled above but double check)
                    if not re.match(r'^\s*([-*•]|\d+\.|\w\.)', line):
                        line = line[0].upper() + line[1:]
                
            sanitized_lines.append(line)
            
        final_text = "\n".join(sanitized_lines).strip()
        
        # Length Guardrail: Max 130-140% of original word count (Align with 30-40% longer)
        output_wc = len(re.findall(r'\w+', final_text))
        if input_wc > 0 and (output_wc / input_wc) > 1.4:
            logger.warning(f"Length Alert: Output is {output_wc/input_wc:.2%}. Applying soft truncation to human limit (1.4x).")
            # Simple heuristic: Truncate at the end of the last sentence within limit
            limit = int(input_wc * 1.4)
            words = final_text.split()
            if len(words) > limit:
                truncated_text = " ".join(words[:limit])
                # Ensure it ends at a sentence boundary if possible
                last_period = truncated_text.rfind('.')
                if last_period != -1:
                    final_text = truncated_text[:last_period+1]
                else:
                    final_text = truncated_text + "..."
                output_wc = len(re.findall(r'\w+', final_text))

        # 10. Final Metrics
        output_stats = profiler_service.analyze(final_text)
        length_ratio = (output_wc / input_wc) if input_wc > 0 else 0
        readability_score = readability_optimizer.calculate_flesch_kincaid(final_text)
        
        duration = time.time() - start_time
        logger.info(f"Pipeline completed in {duration:.2f}s. WC: {input_wc} -> {output_wc} ({length_ratio:.2%}) Score: {readability_score}")
        
        return {
            "original_text": text,
            "humanized_text": final_text,
            "tone_detected": tone,
            "input_metrics": profile_stats,
            "output_metrics": output_stats,
            "readability_score": readability_score,
            "comparison": {
                "input_word_count": input_wc,
                "output_word_count": output_wc,
                "length_ratio": length_ratio,
                "ratio_percentage": f"{length_ratio:.1%}"
            },
            "processing_time": duration
        }

orchestrator_service = OrchestratorService()
