"""
Export endpoints for downloading expense data in various formats
"""

import csv
import io
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_verified_user
from app.core.database import get_db
from app.crud import expense as expense_crud
from app.models.user import User
from app.schemas.expense import PaymentMethodEnum

router = APIRouter(prefix="/exports", tags=["Exports"])


# ============================================
# EXPORT TO CSV
# ============================================


@router.get(
    "/csv",
    summary="Export to CSV",
    description="Export expenses to CSV file with optional filters",
    response_description="CSV file download",
    responses={
        200: {
            "description": "CSV file generated successfully",
            "content": {"text/csv": {}},
        },
        401: {"description": "Not authenticated"},
    },
)
async def export_expenses_to_csv(
    # Date filters
    date_from: Optional[date] = Query(None, description="Start date (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(None, description="End date (YYYY-MM-DD)"),
    month: Optional[int] = Query(
        None, ge=1, le=12, description="Filter by month (1-12)"
    ),
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter by year"),
    # Category filter
    category_id: Optional[int] = Query(None, gt=0, description="Filter by category ID"),
    # Payment method filter
    payment_method: Optional[PaymentMethodEnum] = Query(
        None, description="Filter by payment method"
    ),
    # Include deleted
    include_deleted: bool = Query(
        default=False, description="Include soft-deleted expenses"
    ),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Export expenses to CSV file.

    Generates a CSV file containing expense data with optional filtering.
    The file is automatically named with a timestamp and user ID.

    ### Filters:
    - **Date Range**: Specify date_from and date_to
    - **Month/Year**: Filter by specific month and year
    - **Category**: Filter by category ID
    - **Payment Method**: Filter by payment method
    - **Include Deleted**: Optionally include soft-deleted expenses

    ### CSV Format:
    The exported CSV includes the following columns:
    - ID
    - Date
    - Amount
    - Category
    - Description
    - Payment Method
    - Created At
    - Status (Active/Deleted)

    ### Features:
    - Automatic UTF-8 encoding
    - Proper CSV escaping for special characters
    - Filename format: `expenses_{user_id}_{timestamp}.csv`
    - No limit on exported records

    ### Use Cases:
    - Backup expense data
    - Import into spreadsheet applications
    - Data analysis in Excel/Google Sheets
    - Generate reports for accounting
    """
    # Get expenses based on filters
    if date_from and date_to:
        expenses = await expense_crud.get_by_date_range(
            db=db,
            user_id=current_user.id,
            date_from=date_from,
            date_to=date_to,
            skip=0,
            limit=100000,  # Get all expenses
        )
    elif month and year:
        expenses = await expense_crud.get_by_month(
            db=db, user_id=current_user.id, month=month, year=year
        )
    elif category_id:
        expenses = await expense_crud.get_by_category(
            db=db,
            user_id=current_user.id,
            category_id=category_id,
            skip=0,
            limit=100000,
        )
    elif payment_method:
        expenses = await expense_crud.get_by_payment_method(
            db=db,
            user_id=current_user.id,
            payment_method=payment_method,
            skip=0,
            limit=100000,
        )
    else:
        expenses = await expense_crud.get_all(
            db=db,
            user_id=current_user.id,
            skip=0,
            limit=100000,
            include_deleted=include_deleted,
        )

    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(
        [
            "ID",
            "Date",
            "Amount",
            "Category",
            "Description",
            "Payment Method",
            "Created At",
            "Status",
        ]
    )

    # Write data rows
    for expense in expenses:
        writer.writerow(
            [
                expense.id,
                expense.date.isoformat(),
                float(expense.amount),
                expense.category.name if expense.category else "Unknown",
                expense.description or "",
                expense.payment_method.value,
                expense.created_at.isoformat(),
                "Deleted" if expense.deleted_at else "Active",
            ]
        )

    # Prepare response
    output.seek(0)
    csv_content = output.getvalue()

    # Generate filename
    from datetime import datetime

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"expenses_{current_user.id}_{timestamp}.csv"

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# ============================================
# EXPORT TO PDF
# ============================================


@router.get(
    "/pdf",
    summary="Export to PDF",
    description="Generate a formatted PDF report of expenses",
    response_description="PDF file download",
    responses={
        200: {
            "description": "PDF report generated successfully",
            "content": {"application/pdf": {}},
        },
        401: {"description": "Not authenticated"},
        501: {"description": "ReportLab library not installed"},
    },
)
async def export_expenses_to_pdf(
    # Date filters
    date_from: Optional[date] = Query(None, description="Start date (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(None, description="End date (YYYY-MM-DD)"),
    month: Optional[int] = Query(
        None, ge=1, le=12, description="Filter by month (1-12)"
    ),
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter by year"),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Export expense report to PDF file.

    Generates a professionally formatted PDF report with expense details
    and summary statistics.

    ### Filters:
    - **Date Range**: Specify date_from and date_to
    - **Month/Year**: Filter by specific month and year
    - **All Time**: No filters returns all expenses

    ### PDF Contents:
    1. **Header**: Report title with date period
    2. **Summary Statistics**:
       - Total number of expenses
       - Total amount spent
       - Average expense amount
       - Minimum and maximum amounts
    3. **Expense Details Table** (up to 100 most recent):
       - Date
       - Amount
       - Category (truncated to 20 chars)
       - Description (truncated to 30 chars)

    ### Features:
    - Professional table formatting with colors
    - Automatic pagination for long lists
    - Summary statistics calculated from all expenses
    - Filename format: `expense_report_{user_id}_{timestamp}.pdf`
    - Limited to 100 expenses in detail table

    ### Requirements:
    Requires `reportlab` library. If not installed, returns 501 status
    with installation instructions.

    ### Use Cases:
    - Monthly expense reports
    - Financial summaries for accounting
    - Print-friendly expense documentation
    - Share expense reports with others
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError:
        # If reportlab is not installed, return error message
        return Response(
            content="PDF export requires reportlab library. "
            "Install it with: pip install reportlab",
            status_code=501,
            media_type="text/plain",
        )

    # Get expenses and statistics
    if date_from and date_to:
        expenses = await expense_crud.get_by_date_range(
            db=db,
            user_id=current_user.id,
            date_from=date_from,
            date_to=date_to,
            skip=0,
            limit=1000,
        )
        stats = await expense_crud.get_summary_stats(
            db=db,
            user_id=current_user.id,
            date_from=date_from,
            date_to=date_to,
        )
        period_str = f"{date_from} to {date_to}"
    elif month and year:
        expenses = await expense_crud.get_by_month(
            db=db, user_id=current_user.id, month=month, year=year
        )
        from calendar import monthrange

        _, last_day = monthrange(year, month)
        date_from = date(year, month, 1)
        date_to = date(year, month, last_day)
        stats = await expense_crud.get_summary_stats(
            db=db,
            user_id=current_user.id,
            date_from=date_from,
            date_to=date_to,
        )
        period_str = f"{year}-{month:02d}"
    else:
        expenses = await expense_crud.get_all(
            db=db, user_id=current_user.id, skip=0, limit=1000
        )
        stats = await expense_crud.get_summary_stats(db=db, user_id=current_user.id)
        period_str = "All Time"

    # Create PDF in memory
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # Title
    title = Paragraph(
        f"<b>Expense Report - {period_str}</b>",
        styles["Title"],
    )
    elements.append(title)
    elements.append(Spacer(1, 0.3 * inch))

    # Summary Statistics
    summary_title = Paragraph("<b>Summary Statistics</b>", styles["Heading2"])
    elements.append(summary_title)
    elements.append(Spacer(1, 0.1 * inch))

    summary_data = [
        ["Metric", "Value"],
        ["Total Expenses", f"{stats['total_expenses']}"],
        ["Total Amount", f"${stats['total_amount']:.2f}"],
        ["Average Amount", f"${stats['average_amount']:.2f}"],
        ["Minimum Amount", f"${stats['min_amount']:.2f}"],
        ["Maximum Amount", f"${stats['max_amount']:.2f}"],
    ]

    summary_table = Table(summary_data, colWidths=[2.5 * inch, 2.5 * inch])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ]
        )
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3 * inch))

    # Expense List
    expense_title = Paragraph("<b>Expense Details (Latest 100)</b>", styles["Heading2"])
    elements.append(expense_title)
    elements.append(Spacer(1, 0.1 * inch))

    # Prepare expense data for table
    expense_data = [["Date", "Amount", "Category", "Description"]]

    for expense in expenses[:100]:  # Limit to 100 for PDF
        expense_data.append(
            [
                expense.date.strftime("%Y-%m-%d"),
                f"${float(expense.amount):.2f}",
                (expense.category.name if expense.category else "Unknown")[:20],
                (expense.description or "")[:30],
            ]
        )

    expense_table = Table(
        expense_data,
        colWidths=[1 * inch, 1 * inch, 1.5 * inch, 2.5 * inch],
    )
    expense_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
            ]
        )
    )
    elements.append(expense_table)

    # Build PDF
    doc.build(elements)

    # Prepare response
    buffer.seek(0)
    pdf_content = buffer.getvalue()

    # Generate filename
    from datetime import datetime

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"expense_report_{current_user.id}_{timestamp}.pdf"

    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
