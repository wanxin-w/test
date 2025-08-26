import os
import subprocess

# Define paths
test_results_dir = "test_report"
html_report_dir = os.path.join(test_results_dir, "html")

# Run pytest with allure
subprocess.run(["pytest", "--alluredir", test_results_dir])

# Generate HTML report
subprocess.run(["allure", "generate", test_results_dir, "-o", html_report_dir, "--clean"])

print(f"Allure report generated at: {html_report_dir}")