# Changelog

## 0.2.1 - Search quality update

- Added pre-fetch filtering for repetitive, promotional and keyword-stuffed Ahmia results.
- Added relevance checks so onion results matching only generic terms such as `tor` or `onion` are rejected when the query contains more specific terms.
- Added a second search-query attempt when the first query returns only low-quality results.
- Added a page-content quality check to skip pages dominated by repeated keywords.
- Kept substantial, non-repetitive search snippets as a fallback when an onion page cannot be opened.
- Tightened answer instructions: factual claims must be supported by retrieved fragments, with uncertainty stated explicitly.
- Added offline unit tests for the search-quality filters.

## 0.2.0

- Initial cross-platform installer and portable project layout.
