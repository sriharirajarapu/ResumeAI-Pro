import re


def calculate_ats_score(resume_text, job_description=""):

    score = 0

    text = resume_text.lower()

    # Contact information
    if re.search(r"\b[\w.-]+@[\w.-]+\.\w+\b", text):
        score += 15

    if re.search(r"\b\d{10}\b", text):
        score += 10

    # Important resume sections
    sections = [
        "experience",
        "education",
        "skills",
        "projects"
    ]

    section_score = 0

    for section in sections:

        if section in text:
            section_score += 5

    score += min(section_score, 20)

    # Resume length
    word_count = len(resume_text.split())

    if word_count >= 300:
        score += 15

    if word_count >= 500:
        score += 10

    # Job-description keyword matching
    if job_description:

        job_words = set(
            re.findall(
                r"\b[a-zA-Z][a-zA-Z+#.-]{2,}\b",
                job_description.lower()
            )
        )

        resume_words = set(
            re.findall(
                r"\b[a-zA-Z][a-zA-Z+#.-]{2,}\b",
                text
            )
        )

        if job_words:

            matched = job_words.intersection(
                resume_words
            )

            keyword_ratio = len(matched) / len(job_words)

            score += round(
                min(keyword_ratio * 30, 30)
            )

    return min(score, 100)