
import csv
import io
from datetime import datetime, timezone
from database.db import get_connection
from flask import Blueprint, jsonify, request, send_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


reports_bp = Blueprint("reports", __name__)


def get_report_data(start_date=None, end_date=None):
    """Retrieve safety records from the existing SQLite database."""

    connection = get_connection()

    try:
        tables = {
            "driver_readings": "recorded_at",
            "sensor_readings": "recorded_at",
            "warning_history": "recorded_at",
            "alert_history": "recorded_at",
        }

        result = {}

        for table, date_column in tables.items():
            query = f"SELECT * FROM {table}"
            conditions = []
            params = []

            if start_date:
                conditions.append(f"date({date_column}) >= date(?)")
                params.append(start_date)

            if end_date:
                conditions.append(f"date({date_column}) <= date(?)")
                params.append(end_date)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY " + date_column + " DESC"

            rows = connection.execute(query, params).fetchall()
            result[table] = [dict(row) for row in rows]

        return result

    finally:
        connection.close()


def calculate_statistics(data):
    drivers = data["driver_readings"]
    sensors = data["sensor_readings"]
    warnings = data["warning_history"]
    alerts = data["alert_history"]

    return {
        "total_driver_readings": len(drivers),
        "drowsiness_events": sum(
            1 for row in drivers if row["drowsiness"]
        ),
        "distraction_events": sum(
            1 for row in drivers if row["distraction"]
        ),
        "total_sensor_readings": len(sensors),
        "sensor_warnings": sum(
            1 for row in sensors
            if row["sensor_status"] == "WARNING"
        ),
        "sensor_alerts": sum(
            1 for row in sensors
            if row["sensor_status"] == "ALERT"
        ),
        "total_warnings": len(warnings),
        "total_alerts": len(alerts),
    }


@reports_bp.route("/api/reports/summary", methods=["GET"])
def report_summary():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    try:
        if start_date:
            datetime.strptime(start_date, "%Y-%m-%d")
        if end_date:
            datetime.strptime(end_date, "%Y-%m-%d")

        if start_date and end_date and start_date > end_date:
            return jsonify({
                "success": False,
                "error": "Start date must not be after end date"
            }), 400

        data = get_report_data(start_date, end_date)

        return jsonify({
            "success": True,
            "start_date": start_date,
            "end_date": end_date,
            "statistics": calculate_statistics(data),
            "record_counts": {
                table: len(rows)
                for table, rows in data.items()
            }
        })

    except ValueError:
        return jsonify({
            "success": False,
            "error": "Dates must use YYYY-MM-DD format"
        }), 400
    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@reports_bp.route("/api/reports/csv", methods=["GET"])
def download_csv_report():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    try:
        if start_date:
            datetime.strptime(start_date, "%Y-%m-%d")
        if end_date:
            datetime.strptime(end_date, "%Y-%m-%d")

        if start_date and end_date and start_date > end_date:
            return jsonify({
                "success": False,
                "error": "Start date must not be after end date"
            }), 400

        data = get_report_data(start_date, end_date)

        output = io.StringIO()
        writer = csv.writer(output)

        for table, rows in data.items():
            writer.writerow([table.upper()])
            if rows:
                writer.writerow(rows[0].keys())
                for row in rows:
                    writer.writerow(row.values())
            else:
                writer.writerow(["No records found"])
            writer.writerow([])

        output.seek(0)

        return send_file(
            io.BytesIO(output.getvalue().encode("utf-8-sig")),
            mimetype="text/csv",
            as_attachment=True,
            download_name="sentra_rover_safety_report.csv"
        )

    except ValueError:
        return jsonify({
            "success": False,
            "error": "Dates must use YYYY-MM-DD format"
        }), 400
    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


@reports_bp.route("/api/reports/pdf", methods=["GET"])
def download_pdf_report():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    try:
        if start_date:
            datetime.strptime(start_date, "%Y-%m-%d")
        if end_date:
            datetime.strptime(end_date, "%Y-%m-%d")

        if start_date and end_date and start_date > end_date:
            return jsonify({
                "success": False,
                "error": "Start date must not be after end date"
            }), 400

        data = get_report_data(start_date, end_date)
        statistics = calculate_statistics(data)

        buffer = io.BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            title="SENTRA ROVER Safety Report"
        )

        styles = getSampleStyleSheet()
        story = [
            Paragraph("SENTRA ROVER - Safety Report", styles["Title"]),
            Spacer(1, 12),
            Paragraph(
                f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
                styles["Normal"]
            ),
            Paragraph(
                f"Date range: {start_date or 'All'} to {end_date or 'All'}",
                styles["Normal"]
            ),
            Spacer(1, 16),
            Paragraph("Safety Statistics", styles["Heading2"]),
        ]

        stats_table = [["Metric", "Count"]]
        stats_table.extend(
            [[key.replace("_", " ").title(), str(value)]
             for key, value in statistics.items()]
        )

        table = Table(stats_table, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#15324B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(table)

        for table_name, rows in data.items():
            story.extend([
                Spacer(1, 16),
                Paragraph(
                    table_name.replace("_", " ").title(),
                    styles["Heading2"]
                ),
            ])

            if not rows:
                story.append(
                    Paragraph("No records found.", styles["Normal"])
                )
                continue

            columns = list(rows[0].keys())
            report_table = [[
                Paragraph(str(column), styles["Normal"])
                for column in columns
            ]]

            for row in rows:
                report_table.append([
                    Paragraph(str(row[column]), styles["Normal"])
                    for column in columns
                ])

            record_table = Table(
                report_table,
                repeatRows=1,
                colWidths=[480 / len(columns)] * len(columns)
            )
            record_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCEAF5")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(record_table)

        story.extend([
            Spacer(1, 16),
            Paragraph(
                "Report data reflects records stored in the SENTRA ROVER "
                "database. Simulated sensor readings are not physical "
                "hardware measurements.",
                styles["Italic"]
            ),
        ])

        document.build(story)
        buffer.seek(0)

        return send_file(
            buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name="sentra_rover_safety_report.pdf"
        )

    except ValueError:
        return jsonify({
            "success": False,
            "error": "Dates must use YYYY-MM-DD format"
        }), 400
    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500
