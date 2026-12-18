import argparse
from pathlib import Path
from engine.template_renderer import render_template_pin

def main():
    parser = argparse.ArgumentParser(description="Render a test Pin over a supplied background template.")
    parser.add_argument("--template", required=True, help="Path to a 2:3 PNG background template.")
    parser.add_argument("--output", default="output/dailyculture/geography-template-test.png")
    args = parser.parse_args()

    draft = {
        "kind": "quiz",
        "category": "Geography",
        "title": "Which country has the largest land area in the world?",
        "options": ["Canada", "China", "Russia", "United States"],
    }
    result = render_template_pin(args.template, draft, args.output)
    print(f"Created test Pin: {result}")

if __name__ == "__main__":
    main()
