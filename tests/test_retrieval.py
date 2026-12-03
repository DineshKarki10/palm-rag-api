
"""
Test semantic document retrieval from Qdrant.

Run from the project root:
    python -m scripts.test_retrieval
"""

from app.services.retriever import retrieve_relevant_chunks


def main():

    # Replace this question with something answered by
    # one of the documents you uploaded in Phase 3.
    question = "What are the main topics discussed in this document?"

    print("\nSearching Qdrant...")
    print("Question:", question)

    # Retrieve the five most relevant document chunks.
    results = retrieve_relevant_chunks(
        query=question,
        limit=5
    )

    if not results:
        print("\nNo relevant document chunks were found.")
        return

    print(f"\nRetrieved {len(results)} chunks:\n")

    # Display each retrieved chunk and its source information.
    for index, chunk in enumerate(results, start=1):

        print(f"--- Result {index} ---")

        print("Filename:", chunk["filename"])
        print("Document ID:", chunk["document_id"])
        print("Page:", chunk["page_number"])
        print("Chunk index:", chunk["chunk_index"])
        print("Similarity score:", chunk["score"])

        print("\nRetrieved text:")
        print(chunk["text"])

        print("\n")


if __name__ == "__main__":
    main()
