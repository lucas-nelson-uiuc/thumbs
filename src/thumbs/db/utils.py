import polars as pl

def _clean_identifier(expr: pl.Expr) -> pl.Expr:
        cleaned = expr.cast(pl.String).str.strip_chars().str.to_lowercase()
        digits = cleaned.str.replace_all(r"\D", "")
        normalized_digits = (
            pl.when(
                (digits.str.len_chars() == 11) & digits.str.starts_with("1")
            )
            .then(digits.str.slice(1))
            .otherwise(digits)
        )
        return (
            pl.when(cleaned.str.contains("@"))
            .then(cleaned)
            .otherwise(normalized_digits)
        )