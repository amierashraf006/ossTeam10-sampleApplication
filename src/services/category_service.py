
import json
from pathlib import Path

from receiptsort import DEFAULT_CATEGORIES
# Locate the category settings file inside src/data/.
CATEGORY_FILE = Path(__file__).resolve().parent.parent / "data" / "categories.json"


def load_categories() -> list[str]:
    """Load saved categories from the JSON file."""

    # Create the file with default categories if it doesn't exist.
    if not CATEGORY_FILE.exists():
        save_categories(DEFAULT_CATEGORIES.copy())

    # Read and return the saved category list.
    with CATEGORY_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data["categories"]


def save_categories(categories: list[str]) -> None:
    """Save the category list to the JSON file."""

    data = {"categories": categories}

    with CATEGORY_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def add_category(categories: list[str], category: str) -> list[str]:
    """Add a new category if it is valid and not duplicated."""

    category = category.strip()

    if not category:
        raise ValueError("Category cannot be empty.")

    if category.casefold() in {item.casefold() for item in categories}:
        raise ValueError("This category already exists.")

    updated_categories = categories + [category]
    save_categories(updated_categories)

    return updated_categories


def remove_category(categories: list[str], category: str) -> list[str]:
    """Remove a category from the saved list."""

    if category not in categories:
        raise ValueError("Category does not exist.")

    if len(categories) <= 1:
        raise ValueError("At least one category must remain.")

    updated_categories = [
        item for item in categories if item != category
    ]

    save_categories(updated_categories)

    return updated_categories
