"""Phase 1 gate. Run this before moving on to Phase 2. Exits 0 only if everything passes."""
import sys
import logging
from sqlalchemy import text

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("health")


def check_database() -> tuple[bool, str]:
    try:
        from src.storage.db import engine
        with engine.connect() as conn:
            result = conn.execute(text("SELECT extname FROM pg_extension WHERE extname='vector'"))
            has_vector = result.fetchone() is not None
        if not has_vector:
            return False, "Postgres connected but pgvector extension missing"
        return True, "Postgres + pgvector OK"
    except Exception as e:
        return False, f"Postgres check failed: {e}"


def check_oanda() -> tuple[bool, str]:
    try:
        from src.data.oanda_bridge import health_check
        return health_check()
    except Exception as e:
        return False, f"OANDA check failed: {e}"


def check_anthropic() -> tuple[bool, str]:
    try:
        from src.agents.client import haiku
        text_out, usage = haiku(
            system="Respond with exactly: ok",
            user="health check",
            max_tokens=16,
        )
        if "ok" in text_out.lower():
            return True, f"Anthropic OK (model reachable, used {usage['output_tokens']} output tokens)"
        return False, f"Anthropic reachable but unexpected response: {text_out!r}"
    except Exception as e:
        return False, f"Anthropic check failed: {e}"


def main() -> int:
    checks = [
        ("Database", check_database),
        ("OANDA", check_oanda),
        ("Anthropic", check_anthropic),
    ]
    all_ok = True
    print()
    for name, fn in checks:
        ok, msg = fn()
        symbol = "✓" if ok else "✗"
        print(f"  {symbol} {name:12} {msg}")
        if not ok:
            all_ok = False
    print()
    if all_ok:
        print("All systems green. Phase 1 complete — proceed to Phase 2.")
        return 0
    else:
        print("One or more checks failed. Fix before proceeding.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
