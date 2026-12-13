
import tempfile
import time
from pathlib import Path

# Import the functions provided by the receiptsort library.
# The fallback supports installations where the functions
# are only available inside receiptsort.core.
try:
    from receiptsort import extract_zip, parse_document, export_to_excel
except ImportError:
    from receiptsort.core import extract_zip, parse_document, export_to_excel


# File formats supported by the receiptsort library.
SUPPORTED_FILES = {
    ".jpeg", ".jpg", ".png", ".pdf", ".csv", ".xlsx"
}


def process_documents(
    selected_paths: list[Path],
    api_key: str = "",
    categories: list[str] | None = None,
) -> tuple[list[dict], list[str]]:
    """
    Extract and process receipt documents.

    Args:
        selected_paths: List of files or ZIP archives selected by the user.
        api_key: Gemini API key used for AI document processing.

    Returns:
        A tuple containing:
        - all_records: Successfully extracted receipt records.
        - errors: Error messages for files that could not be processed.
    """

    # Store all successfully parsed records and processing errors.
    all_records = []
    errors = []

    # Create a temporary directory for extracting ZIP archives.
    # It is automatically deleted when processing finishes.
    try:
        with tempfile.TemporaryDirectory(
            prefix="receiptsort_"
        ) as temp_dir:

            temp_root = Path(temp_dir)

            # Process each file or ZIP archive selected by the user.
            for index, source in enumerate(
                selected_paths, start=1
            ):
                try:
                    # Check whether the selected file is a ZIP archive.
                    if source.suffix.lower() == ".zip":

                        # Give each ZIP archive its own extraction folder.
                        extract_dir = temp_root / f"zip_{index}"
                        extract_dir.mkdir(
                            parents=True,
                            exist_ok=True
                        )

                        # Extract supported documents from the ZIP archive.
                        extracted = extract_zip(
                            str(source),
                            str(extract_dir)
                        )

                        documents = [Path(p) for p in extracted]

                    else:
                        # If it is not a ZIP file, process it directly.
                        documents = [source]

                    # Process each document found.
                    for document in documents:

                        # Skip files with unsupported extensions.
                        if document.suffix.lower() not in SUPPORTED_FILES:
                            continue

                        try:
                            kwargs = {}

                            # Pass the API key if the user provided one.
                            if api_key:
                                kwargs["api_key"] = api_key

                            # Pass the user's selected categories to the receiptsort library.
                            if categories is not None:
                                kwargs["categories"] = categories

                            # Retry AI parsing when the Gemini service is overloaded.
                            max_retries = 5

                            for attempt in range(max_retries + 1):
                                try:
                                    parsed = parse_document(str(document), **kwargs)
                                    break
                                except Exception as exc:
                                    error_message = str(exc).lower()
                                    
                                    retryable = any(
                                        keyword in error_message
                                        for keyword in (
                                            "high demand",
                                            "overloaded",
                                            "503",
                                            "unavailable",
                                )
                         )

                                     # Raise the error if it cannot be retried
                                    # or the maximum retry count is reached.
                                    if not retryable or attempt == max_retries:
                                        raise

                                    # Increase the waiting time before each retry.
                                    time.sleep(2 ** attempt)

                            # Ensure the result is a list of records.
                            if isinstance(parsed, dict):
                                parsed = [parsed]

                            # Add successfully parsed records to the results.
                            if parsed:
                                all_records.extend(parsed)

                        except Exception as exc:
                            # Record the error without stopping other documents.
                            errors.append(
                                f"{document.name}: {exc}"
                            )

                except Exception as exc:
                    # Handle errors related to the selected file or ZIP archive.
                    errors.append(f"{source.name}: {exc}")

    except Exception as exc:
        # Handle unexpected errors during the overall processing operation.
        errors.append(f"Processing failed: {exc}")

    # Return both successful records and any errors to the application.
    return all_records, errors


def export_records(
    records: list[dict],
    output_path: str,
) -> None:
    """
    Export extracted receipt records into an Excel workbook.

    Args:
        records: List of extracted receipt records.
        output_path: Destination path for the Excel file.
    """

    # Use the export function provided by the receiptsort library.
    export_to_excel(records, output_path)
