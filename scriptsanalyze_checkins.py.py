import csv
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "wellbeing.db"
DEFAULT_CSV_NAME = "haftalik_iyi_olus_checkin.csv"


def find_csv_file(explicit_path: str | None = None) -> Path | None:
    """Önce verilen yolu, sonra proje içi yolları, en son Downloads klasörünü kontrol eder."""
    if explicit_path:
        candidate = Path(explicit_path).expanduser()
        return candidate if candidate.exists() else None

    local_candidates = [
        BASE_DIR / DEFAULT_CSV_NAME,
        BASE_DIR / "data" / DEFAULT_CSV_NAME,
    ]
    for path in local_candidates:
        if path.exists():
            return path

    downloads_dir = Path.home() / "Downloads"
    if downloads_dir.exists():
        matches = sorted(
            downloads_dir.glob("haftalik_iyi_olus_checkin*.csv"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if matches:
            return matches[0]

    return None


def parse_int_or_none(value: str | None) -> int | None:
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    return int(float(cleaned))


def import_csv_to_db(cursor: sqlite3.Cursor, csv_path: Path) -> tuple[int, int]:
    """CSV satırlarını okuyup weekly_wellbeing_checkins tablosuna aktarır."""
    inserted_count = 0
    skipped_count = 0

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            response_id = (row.get("response_id") or "").strip()
            week_start_date = (row.get("week_start_date") or "").strip()
            team_or_unit = (row.get("team_or_unit") or "").strip()
            energy_score = parse_int_or_none(row.get("energy_score"))
            clarity_score = parse_int_or_none(row.get("clarity_motivation_score"))
            driver_tag = (row.get("driver_tag") or "").strip()
            support_need = (row.get("support_need") or "").strip()
            raw_note = (row.get("optional_note") or "").strip()
            optional_note = raw_note if raw_note else None

            if not response_id or energy_score is None or clarity_score is None:
                skipped_count += 1
                continue

            cursor.execute(
                """
                INSERT OR IGNORE INTO weekly_wellbeing_checkins (
                    response_id,
                    week_start_date,
                    team_or_unit,
                    energy_score,
                    clarity_motivation_score,
                    driver_tag,
                    support_need,
                    optional_note
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    response_id,
                    week_start_date,
                    team_or_unit,
                    energy_score,
                    clarity_score,
                    driver_tag,
                    support_need,
                    optional_note,
                ),
            )
            if cursor.rowcount > 0:
                inserted_count += 1
            else:
                skipped_count += 1

    return inserted_count, skipped_count


def print_summary(cursor: sqlite3.Cursor) -> None:
    total_rows = cursor.execute(
        "SELECT COUNT(*) FROM weekly_wellbeing_checkins"
    ).fetchone()[0]

    print(f"\n=== EKİP BAZLI HAFTALIK NABIZ ÖZETİ (Toplam Kayıt: {total_rows}) ===")
    rows = cursor.execute(
        """
        SELECT
            team_or_unit,
            COUNT(*) AS cnt,
            ROUND(AVG(energy_score), 2) AS avg_energy,
            ROUND(AVG(clarity_motivation_score), 2) AS avg_clarity
        FROM weekly_wellbeing_checkins
        GROUP BY team_or_unit
        ORDER BY AVG(energy_score) ASC
        """
    ).fetchall()

    for team, count, avg_energy, avg_clarity in rows:
        status = "Destek Gerekli" if avg_energy < 3.0 else "Dengeli"
        print(
            f"- {team} ({count} yanıt): Enerji={avg_energy}/5 | "
            f"Netlik={avg_clarity}/5 -> Durum: {status}"
        )


def run_pipeline(csv_arg: str | None = None) -> None:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    schema_sql = (BASE_DIR / "sql" / "01_schema.sql").read_text(encoding="utf-8")
    seed_sql = (BASE_DIR / "sql" / "02_seed_data.sql").read_text(encoding="utf-8")
    cursor.executescript(schema_sql)
    cursor.executescript(seed_sql)

    csv_file = find_csv_file(csv_arg)
    if csv_file:
        inserted, skipped = import_csv_to_db(cursor, csv_file)
        print(f"CSV kaynağı bulundu: {csv_file}")
        print(f"Yeni eklenen satır: {inserted} | Atlanan/mevcut satır: {skipped}")
    else:
        print(
            "Uyarı: Otomatik CSV dosyası bulunamadı. Yalnızca seed verileriyle özet çıkarılıyor."
        )

    conn.commit()
    print_summary(cursor)
    conn.close()


if __name__ == "__main__":
    custom_csv = sys.argv[1] if len(sys.argv) > 1 else None
    run_pipeline(custom_csv)