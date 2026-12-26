import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"

INPUT_FILE = DATA / "skill_gap_summary.csv"
OUTPUT_FILE = DATA / "personalized_skill_recommendations.csv"


LEARNING_GUIDE = {
    "python": {
        "focus": "Python fundamentals, functions, OOP and libraries",
        "project": "Build a data analysis application",
        "duration": "3-4 weeks"
    },
    "sql": {
        "focus": "Joins, subqueries, CTEs and window functions",
        "project": "Build a SQL-based business analytics project",
        "duration": "2-3 weeks"
    },
    "aws": {
        "focus": "AWS fundamentals, S3, EC2 and cloud deployment",
        "project": "Deploy a machine learning application on AWS",
        "duration": "3-4 weeks"
    },
    "tableau": {
        "focus": "Data visualization, dashboards and calculated fields",
        "project": "Create an interactive business dashboard",
        "duration": "2 weeks"
    },
    "java": {
        "focus": "OOP, collections, exception handling and Java fundamentals",
        "project": "Build a Java-based management system",
        "duration": "3-4 weeks"
    },
    "azure": {
        "focus": "Azure fundamentals and cloud services",
        "project": "Deploy a data analytics solution on Azure",
        "duration": "3-4 weeks"
    },
    "nlp": {
        "focus": "Text preprocessing, tokenization, embeddings and transformers",
        "project": "Build an NLP-based text classification system",
        "duration": "3-4 weeks"
    },
    "deep learning": {
        "focus": "Neural networks, backpropagation and optimizers",
        "project": "Build an image classification model",
        "duration": "4-5 weeks"
    },
    "scikit-learn": {
        "focus": "Preprocessing, model training and evaluation",
        "project": "Build an end-to-end ML prediction pipeline",
        "duration": "2-3 weeks"
    },
    "tensorflow": {
        "focus": "Neural networks and deep learning model development",
        "project": "Build a neural network classification model",
        "duration": "3-4 weeks"
    },
    "communication": {
        "focus": "Presentation, professional communication and teamwork",
        "project": "Present a technical project to an audience",
        "duration": "2-3 weeks"
    },
    "leadership": {
        "focus": "Team coordination, decision-making and problem-solving",
        "project": "Lead a small group project",
        "duration": "2-3 weeks"
    }
}


def generate_recommendations(gaps=None):

    print("Loading skill gap report...")

    if gaps is None:

        if not INPUT_FILE.exists():
            raise FileNotFoundError(
                "Skill gap summary not found. Run skill gap analysis first."
            )

        gaps = pd.read_csv(INPUT_FILE)

    if gaps.empty:
        return pd.DataFrame()

    recommendations = []

    for _, row in gaps.iterrows():

        skill = str(row["missing_skill"]).lower().strip()

        guide = LEARNING_GUIDE.get(
            skill,
            {
                "focus": f"Learn the fundamentals and practical applications of {skill}",
                "project": f"Build a practical project using {skill}",
                "duration": "2-3 weeks"
            }
        )

        recommendations.append({
            "skill": skill,
            "priority": row["priority"],
            "jobs_requiring_skill": row["jobs_requiring_skill"],
            "learning_focus": guide["focus"],
            "recommended_project": guide["project"],
            "estimated_learning_time": guide["duration"]
        })

    result = pd.DataFrame(recommendations)

    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    result["priority_rank"] = (
        result["priority"].map(priority_order).fillna(4)
    )

    result = result.sort_values(
        ["priority_rank", "jobs_requiring_skill"],
        ascending=[True, False]
    )

    result.insert(
        0,
        "recommendation_rank",
        range(1, len(result) + 1)
    )

    result.drop(columns=["priority_rank"], inplace=True)

    if gaps is None:
        result.to_csv(OUTPUT_FILE, index=False)

    print("\nPERSONALIZED SKILL RECOMMENDATIONS")
    print("=" * 60)

    print(result.head(15).to_string(index=False))

    print("\nTotal skills recommended:", len(result))

    return result


if __name__ == "__main__":

    result = generate_recommendations()

    if not result.empty:
        result.to_csv(OUTPUT_FILE, index=False)
        print("Saved:", OUTPUT_FILE)