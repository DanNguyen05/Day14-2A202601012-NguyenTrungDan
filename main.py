import asyncio
import json
import os
import time

from agent.main_agent import MainAgent
from engine.llm_judge import LLMJudge
from engine.retrieval_eval import RetrievalEvaluator
from engine.runner import BenchmarkRunner


async def run_benchmark_with_results(agent_version: str):
    print(f"Khoi dong Benchmark cho {agent_version}...")

    if not os.path.exists("data/golden_set.jsonl"):
        print("Thieu data/golden_set.jsonl. Hay chay 'python data/synthetic_gen.py' truoc.")
        return None, None

    with open("data/golden_set.jsonl", "r", encoding="utf-8") as f:
        dataset = [json.loads(line) for line in f if line.strip()]

    if not dataset:
        print("File data/golden_set.jsonl rong. Hay tao it nhat 1 test case.")
        return None, None

    runner = BenchmarkRunner(MainAgent(version=agent_version), RetrievalEvaluator(), LLMJudge())
    results = await runner.run_all(dataset)

    total = len(results)
    summary = {
        "metadata": {
            "version": agent_version,
            "total": total,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        },
        "metrics": {
            "avg_score": round(sum(r["judge"]["final_score"] for r in results) / total, 3),
            "hit_rate": round(sum(r["ragas"]["retrieval"]["hit_rate"] for r in results) / total, 3),
            "mrr": round(sum(r["ragas"]["retrieval"]["mrr"] for r in results) / total, 3),
            "agreement_rate": round(sum(r["judge"]["agreement_rate"] for r in results) / total, 3),
            "latency_seconds": round(sum(r["latency"] for r in results) / total, 4),
        },
        "quality_signals": {
            "avg_faithfulness": round(sum(r["ragas"]["faithfulness"] for r in results) / total, 3),
            "avg_relevancy": round(sum(r["ragas"]["relevancy"] for r in results) / total, 3),
        },
    }
    return results, summary


async def run_benchmark(version):
    _, summary = await run_benchmark_with_results(version)
    return summary


async def main():
    v1_results, v1_summary = await run_benchmark_with_results("Agent_V1_Base")
    v2_results, v2_summary = await run_benchmark_with_results("Agent_V2_Optimized")

    if not v1_summary or not v2_summary:
        print("Khong the chay Benchmark. Kiem tra lai data/golden_set.jsonl.")
        return

    print("\n--- KET QUA SO SANH (REGRESSION) ---")
    delta_score = v2_summary["metrics"]["avg_score"] - v1_summary["metrics"]["avg_score"]
    delta_hit = v2_summary["metrics"]["hit_rate"] - v1_summary["metrics"]["hit_rate"]
    delta_mrr = v2_summary["metrics"]["mrr"] - v1_summary["metrics"]["mrr"]
    print(f"V1 Score: {v1_summary['metrics']['avg_score']}")
    print(f"V2 Score: {v2_summary['metrics']['avg_score']}")
    print(f"Delta: {'+' if delta_score >= 0 else ''}{delta_score:.2f}")

    os.makedirs("reports", exist_ok=True)
    summary_payload = {
        **v2_summary,
        "regression": {
            "baseline_version": v1_summary["metadata"]["version"],
            "target_version": v2_summary["metadata"]["version"],
            "delta_avg_score": round(delta_score, 3),
            "delta_hit_rate": round(delta_hit, 3),
            "delta_mrr": round(delta_mrr, 3),
            "release_gate": "approve" if delta_score > 0 and delta_hit >= 0 and delta_mrr >= 0 else "rollback",
        },
        "comparison": {
            "baseline": v1_summary,
            "target": v2_summary,
        },
    }
    with open("reports/summary.json", "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, ensure_ascii=False, indent=2)
    with open("reports/benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "baseline_version": v1_summary["metadata"]["version"],
                "target_version": v2_summary["metadata"]["version"],
                "baseline_results": v1_results,
                "target_results": v2_results,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    if delta_score > 0:
        print("QUYET DINH: CHAP NHAN BAN CAP NHAT (APPROVE)")
    else:
        print("QUYET DINH: TU CHOI (BLOCK RELEASE)")


if __name__ == "__main__":
    asyncio.run(main())
