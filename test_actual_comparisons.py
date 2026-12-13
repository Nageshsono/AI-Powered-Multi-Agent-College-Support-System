
import importlib
import re
import agent.course_agent as ca

importlib.invalidate_caches()
ca = importlib.reload(ca)

branches = ["cse", "aiml", "ece", "mechanical", "civil"]

tests = [
    (a, b)
    for i, a in enumerate(branches)
    for b in branches[i + 1:]
]

passed = 0
failed = 0

print("\n========== ACTUAL ANSWER TEST ==========\n")

for a, b in tests:
    for first, second in [(a, b), (b, a)]:

        first_name = ca.BRANCH_NAMES[first]
        second_name = ca.BRANCH_NAMES[second]

        question = f"Difference between {first_name} and {second_name}"

        try:
            answer = ca.course_agent(question)

            heading_ok = (
                f"### {first_name} vs {second_name}" in answer
            )

            table_ok = (
                f"| Comparison Area | {first_name} | {second_name} |"
                in answer
            )

            main_match = re.search(
                r"\*\*Main Difference:\*\*\s*(.*?)(?=\n###|\Z)",
                answer,
                re.DOTALL
            )

            main_order_ok = False

            if main_match:
                detected = ca.detect_branches(main_match.group(1))
                main_order_ok = detected == [first, second]

            no_similarities = "### Similarities" not in answer

            if all([
                heading_ok,
                table_ok,
                main_order_ok,
                no_similarities
            ]):
                print(f"PASS: {question}")
                passed += 1
            else:
                print(f"FAIL: {question}")
                print("Heading:", heading_ok)
                print("Table order:", table_ok)
                print("Main Difference order:", main_order_ok)
                print("No Similarities:", no_similarities)
                failed += 1

        except Exception as e:
            print(f"ERROR: {question}: {e}")
            failed += 1

print("\n========== FINAL RESULT ==========")
print("Total:", passed + failed)
print("Passed:", passed)
print("Failed:", failed)
