document.addEventListener("DOMContentLoaded", function () {

    const resumeInput = document.getElementById("resume");
    const fileName = document.getElementById("file-name");
    const uploadArea = document.getElementById("upload-area");
    const analyzeBtn = document.getElementById("analyze-btn");
    const form = document.getElementById("resume-form");
    const loading = document.getElementById("loading");
    const resultSection = document.getElementById("result");

    // =========================
    // Resume File Selection
    // =========================

    if (resumeInput) {

        resumeInput.addEventListener("change", function () {

            if (this.files.length > 0) {

                const file = this.files[0];

                // Check file type
                if (file.type !== "application/pdf") {
                    alert("Please upload a PDF resume.");
                    this.value = "";
                    return;
                }

                // Check file size - 5 MB
                if (file.size > 5 * 1024 * 1024) {
                    alert("Resume size must be less than 5 MB.");
                    this.value = "";
                    return;
                }

                if (fileName) {
                    fileName.textContent = "Selected: " + file.name;
                    fileName.style.display = "block";
                }

                if (uploadArea) {
                    uploadArea.classList.add("file-selected");
                }
            }
        });
    }


    // =========================
    // Drag & Drop
    // =========================

    if (uploadArea) {

        uploadArea.addEventListener("dragover", function (event) {
            event.preventDefault();
            uploadArea.classList.add("dragover");
        });

        uploadArea.addEventListener("dragleave", function () {
            uploadArea.classList.remove("dragover");
        });

        uploadArea.addEventListener("drop", function (event) {

            event.preventDefault();

            uploadArea.classList.remove("dragover");

            const files = event.dataTransfer.files;

            if (files.length > 0) {

                const file = files[0];

                if (file.type !== "application/pdf") {
                    alert("Please upload a PDF resume.");
                    return;
                }

                if (file.size > 5 * 1024 * 1024) {
                    alert("Resume size must be less than 5 MB.");
                    return;
                }

                resumeInput.files = files;

                if (fileName) {
                    fileName.textContent = "Selected: " + file.name;
                    fileName.style.display = "block";
                }

                uploadArea.classList.add("file-selected");
            }
        });
    }


    // =========================
    // Resume Analysis
    // =========================

    if (form) {

        form.addEventListener("submit", async function (event) {

            event.preventDefault();

            if (!resumeInput || resumeInput.files.length === 0) {
                alert("Please select a resume first.");
                return;
            }

            const formData = new FormData(form);

            // Show loading
            if (loading) {
                loading.style.display = "block";
            }

            if (analyzeBtn) {
                analyzeBtn.disabled = true;
                analyzeBtn.innerHTML = "Analyzing...";
            }

            if (resultSection) {
                resultSection.style.display = "none";
            }

            try {

                const response = await fetch("/analyze", {
                    method: "POST",
                    body: formData
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || "Unable to analyze the resume."
                    );
                }

                displayResults(data);

            } catch (error) {

                console.error("Analysis Error:", error);

                alert(
                    error.message ||
                    "Unable to analyze the resume. Please check the server logs."
                );

            } finally {

                if (loading) {
                    loading.style.display = "none";
                }

                if (analyzeBtn) {
                    analyzeBtn.disabled = false;
                    analyzeBtn.innerHTML = "Analyze Resume";
                }
            }
        });
    }


    // =========================
    // Display Results
    // =========================

    function displayResults(data) {

        if (!resultSection) {
            console.log("Analysis Result:", data);
            return;
        }

        resultSection.style.display = "block";

        // ATS Score
        const atsScore = document.getElementById("ats-score");

        if (atsScore && data.ats_score !== undefined) {
            atsScore.textContent = data.ats_score + "%";
        }


        // Job Match Percentage
        const matchScore = document.getElementById("match-score");

        if (matchScore && data.match_percentage !== undefined) {
            matchScore.textContent = data.match_percentage + "%";
        }


        // Candidate Name
        const candidateName = document.getElementById("candidate-name");

        if (candidateName && data.candidate_name) {
            candidateName.textContent = data.candidate_name;
        }


        // Skills
        const skillsContainer = document.getElementById("skills");

        if (skillsContainer && data.skills) {

            skillsContainer.innerHTML = "";

            data.skills.forEach(function (skill) {

                const skillElement = document.createElement("span");

                skillElement.className = "skill-tag";

                skillElement.textContent = skill;

                skillsContainer.appendChild(skillElement);
            });
        }


        // Suggestions
        const suggestions = document.getElementById("suggestions");

        if (suggestions && data.suggestions) {

            suggestions.innerHTML = "";

            data.suggestions.forEach(function (suggestion) {

                const li = document.createElement("li");

                li.textContent = suggestion;

                suggestions.appendChild(li);
            });
        }


        // Job Match Details
        const jobMatch = document.getElementById("job-match");

        if (jobMatch && data.job_match) {
            jobMatch.textContent = data.job_match;
        }


        // Resume Summary
        const summary = document.getElementById("summary");

        if (summary && data.summary) {
            summary.textContent = data.summary;
        }


        // Scroll to results
        resultSection.scrollIntoView({
            behavior: "smooth"
        });
    }


    // =========================
    // Smooth Navigation
    // =========================

    document.querySelectorAll('a[href^="#"]').forEach(function (link) {

        link.addEventListener("click", function (event) {

            const targetId = this.getAttribute("href");

            const target = document.querySelector(targetId);

            if (target) {

                event.preventDefault();

                target.scrollIntoView({
                    behavior: "smooth"
                });
            }
        });
    });


    // =========================
    // Character Counter
    // =========================

    const jobDescription = document.getElementById("job-description");
    const charCount = document.getElementById("char-count");

    if (jobDescription && charCount) {

        jobDescription.addEventListener("input", function () {

            charCount.textContent =
                this.value.length + " characters";

        });
    }

});