from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden
from django.utils import timezone
from django.core.mail import EmailMultiAlternatives
from django.conf import settings

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

from io import BytesIO
from email.mime.image import MIMEImage

from .models import Crop, Advisory
from .forms import CropRecommendationForm, CropForm
from accounts.models import Farmer


def crop_list(request):
    crops = Crop.objects.all()
    return render(request, 'crops/crop_list.html', {'crops': crops})


def crop_detail(request, pk):
    crop = get_object_or_404(Crop, pk=pk)
    return render(request, 'crops/crop_detail.html', {'crop': crop})

@login_required
def add_crop(request):
    # ✅ Only admin can access this view
    if request.user.email != "admin@gmail.com":
        messages.error(request, "🚫 You are not authorized to add crops.")
        return redirect('crops:crop_list')

    if request.method == 'POST':
        form = CropForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Crop added successfully!")
            return redirect('crops:crop_list')
    else:
        form = CropForm()

    return render(request, 'crops/add_crop.html', {'form': form})


@login_required
def edit_crop(request, pk):
    if request.user.email != "admin@gmail.com":
        messages.error(request, "🚫 You are not authorized to edit crops.")
        return redirect('crops:crop_list')

    crop = get_object_or_404(Crop, pk=pk)
    if request.method == 'POST':
        form = CropForm(request.POST, instance=crop)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Crop updated successfully!")
            return redirect('crops:crop_list')
    else:
        form = CropForm(instance=crop)

    return render(request, 'crops/add_crop.html', {'form': form})


@login_required
def delete_crop(request, pk):
    if request.user.email != "admin@gmail.com":
        messages.error(request, "🚫 You are not authorized to delete crops.")
        return redirect('crops:crop_list')

    crop = get_object_or_404(Crop, pk=pk)
    crop.delete()
    messages.success(request, "🗑️ Crop deleted successfully!")
    return redirect('crops:crop_list')


@login_required
def get_recommendation(request):
    if request.method == 'POST':
        form = CropRecommendationForm(request.POST)
        if form.is_valid():
            soil_type = form.cleaned_data.get('soil_type')
            rainfall = form.cleaned_data.get('rainfall')
            season = form.cleaned_data.get('season')

            action = request.POST.get('action')

            # 🚜 Option 1: Normal Recommendation
            if action == 'recommend':
                crops = Crop.objects.filter(
                    ideal_soil__icontains=soil_type,
                    season__icontains=season,
                    ideal_rainfall__icontains=rainfall
                )

                farmer = request.user.farmer
                recommended_names = ", ".join([crop.name for crop in crops]) if crops else "No match found"
                recommendation_text = f"Recommended crops for '{soil_type}' soil, {rainfall} rainfall, and '{season}' season: {recommended_names}."

                advisory = Advisory.objects.create(
                    farmer=farmer,
                    rainfall=rainfall,
                    season=season,
                    recommendation_text=recommendation_text
                )

                request.session['recommended_crop_ids'] = [crop.id for crop in crops]

                return redirect('crops:advisory_result')

            # 🌿 Option 2: Sustainable Crop Recommendation
            elif action == 'sustainable':
                request.session['soil_type'] = soil_type
                request.session['rainfall'] = rainfall
                request.session['season'] = season
                return redirect('crops:sustainable_crops')

    else:
        form = CropRecommendationForm()

    return render(request, 'crops/get_recommendation.html', {'form': form})


@login_required
def sustainable_crops(request):
    # Retrieve form selections stored in session
    soil_type = request.session.get('soil_type')
    rainfall = request.session.get('rainfall')
    season = request.session.get('season')

    farmer = request.user.farmer
    # advisory = Advisory.objects.filter(farmer=farmer).last()

    sustainable_crops = Crop.objects.filter(
        ideal_soil__icontains=soil_type,
        season__icontains=season,
        ideal_rainfall__icontains=rainfall,
        sustainability_score__gt=9
    ).order_by('-sustainability_score')

    return render(request, 'crops/sustainable_crops.html', {
        'soil_type': soil_type,
        'rainfall': rainfall,
        'season': season,
        'sustainable_crops': sustainable_crops,
        'farmer': farmer,
        'now': timezone.now(),
    })


@login_required
def advisory_result(request):
    farmer = request.user.farmer
    advisory = Advisory.objects.filter(farmer=farmer).last()

    # Retrieve crops from session
    crop_ids = request.session.get('recommended_crop_ids', [])
    crops = Crop.objects.filter(id__in=crop_ids)

    return render(request, 'crops/advisory_result.html', {
        'advisory': advisory,
        'crops': crops,
        'farmer': farmer
    })


@login_required
def advisory_pdf(request):
    from reportlab.platypus import Image, Table, TableStyle

    farmer = request.user.farmer
    advisory = Advisory.objects.filter(farmer=farmer).last()
    crop_ids = request.session.get('recommended_crop_ids', [])
    crops = Crop.objects.filter(id__in=crop_ids)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=60, bottomMargin=40)
    elements = []

    # --- Styles ---
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name="TitleStyle",
        parent=styles['Heading1'],
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#1b5e20"),
        alignment=1,  # center
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        name="SubtitleStyle",
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor("#2e7d32"),
        alignment=1,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        name="HeadingStyle",
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor("#1b5e20"),
        spaceAfter=8
    )

    text_style = ParagraphStyle(
        name="TextStyle",
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        spaceAfter=6
    )

    # --- Header (Logo + Website name + contact info) ---
    import os
    from django.conf import settings
    from reportlab.platypus import Image

    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "agri.png")  # absolute file path
    img = Image(logo_path, width=25, height=25)


    # Create a header table with logo + title text
    header_table = Table(
        [[img, Paragraph("<b>AgriSmart Advisory System</b>", title_style)]],
        colWidths=[35, 300]
    )
    header_table.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("ALIGN", (0, 0), (0, 0), "RIGHT"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ("TOPPADDING", (0, 0), (-1, -1), 0),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
]))
    elements.append(header_table)

    elements.append(Paragraph("Email: harshtheking565@gmail.com | Mobile: +91 83185 24629", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1b5e20")))
    elements.append(Spacer(1, 15))

    # --- Advisory Info ---
    elements.append(Paragraph("🌱 Farmer Advisory Summary", heading_style))
    elements.append(Paragraph(f"<b>Farmer Name:</b> {farmer.full_name}", text_style))
    elements.append(Paragraph(f"<b>Season:</b> {advisory.season}", text_style))
    elements.append(Paragraph(f"<b>Rainfall:</b> {advisory.rainfall}", text_style))
    elements.append(Paragraph(f"<b>Recommendation Summary:</b> {advisory.recommendation_text}", text_style))
    elements.append(Spacer(1, 20))

    # --- Crop Cards Section ---
    if crops.exists():
        # Add heading with logo (instead of 🌾)
        crops_logo = Image(logo_path, width=18, height=18)
        crops_header = Table(
            [[crops_logo, Paragraph("<b>Recommended Crops</b>", heading_style)]],
            colWidths=[20, 200]
        )
        crops_header.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))
        elements.append(crops_header)
        elements.append(Spacer(1, 10))

        for crop in crops:
            crop_data = [
                ["Crop Name:", crop.name],
                ["Ideal Soil:", crop.ideal_soil],
                ["Ideal Rainfall:", crop.ideal_rainfall],
                ["Season:", crop.season],
                ["Fertilizer Recommendation:", crop.fertilizer_recommendation],
            ]
            table = Table(crop_data, colWidths=[150, 350])
            table.setStyle(TableStyle([
                ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#1b5e20")),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#a5d6a7")),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10.5),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor("#1b5e20")),
                ('BACKGROUND', (0, 0), (-1, -1), colors.whitesmoke),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.Color(0.96, 0.98, 0.96)]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            elements.append(table)
            elements.append(Spacer(1, 15))
    else:
        elements.append(Paragraph("No matching crops found for the given conditions.", text_style))

    # --- Footer ---
    elements.append(Spacer(1, 20))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1b5e20")))
    elements.append(Paragraph("© 2025 AgriSmart Advisory System | Empowering Farmers with Data-driven Insights", subtitle_style))

    # --- Build the PDF ---
    doc.build(elements)

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=\"Crop_Advisory_{farmer.full_name}.pdf\"'
    return response


@login_required
def advisory_email(request):
    farmer = request.user.farmer
    advisory = Advisory.objects.filter(farmer=farmer).last()
    crop_ids = request.session.get('recommended_crop_ids', [])
    crops = Crop.objects.filter(id__in=crop_ids)

    subject = "🌿 Your Crop Advisory Report | AgriSmart System"
    from_email = settings.DEFAULT_FROM_EMAIL
    to = [farmer.user.email]

    crop_rows = "".join([
        f"""
        <tr>
            <td style='border:1px solid #c8e6c9;padding:8px;font-weight:bold;color:#1b5e20'>{c.name}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.ideal_soil}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.ideal_rainfall}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.season}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.fertilizer_recommendation}</td>
        </tr>
        """ for c in crops
    ])

    html_content = f"""
    <html>
    <body style="font-family:Arial, sans-serif;background-color:#f9fbe7;margin:0;padding:0;">
        <div style="max-width:700px;margin:20px auto;background:#ffffff;padding:25px;border-radius:10px;box-shadow:0 0 10px rgba(0,0,0,0.05);">
            
            <!-- Header -->
            <div style="text-align:center;border-bottom:3px solid #1b5e20;padding-bottom:10px;margin-bottom:20px;">
                <img src="cid:logo_image" alt="AgriSmart Logo" width="40" style="vertical-align:middle;margin-right:10px;">
                <span style="font-size:24px;font-weight:bold;color:#1b5e20;">AgriSmart Advisory System</span>
                <p style="color:#2e7d32;margin-top:5px;">Email: harshtheking565@gmail.com | Mobile: +91 83185 24629</p>
            </div>

            <h2 style="color:#1b5e20;">🌿 Farmer Advisory Summary</h2>
            <p><b>👨‍🌾 Farmer Name:</b> {farmer.full_name}</p>
            <p><b>📅 Season:</b> {advisory.season}</p>
            <p><b>💧 Rainfall:</b> {advisory.rainfall}</p>
            <p><b>📋 Recommendation Summary:</b> {advisory.recommendation_text}</p>

            <h3 style="color:#1b5e20;margin-top:25px;">🌾 Recommended Crops</h3>
            <table style="border-collapse:collapse;width:100%;margin-top:10px;">
                <thead>
                    <tr style="background-color:#e8f5e9;color:#1b5e20;text-align:left;">
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Crop Name</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Ideal Soil</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Ideal Rainfall</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Season</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Fertilizer</th>
                    </tr>
                </thead>
                <tbody>
                    {crop_rows}
                </tbody>
            </table>

            <div style="text-align:center;margin-top:25px;padding-top:15px;border-top:2px solid #c8e6c9;">
                <p style="color:#2e7d32;font-size:13px;">
                    © 2025 AgriSmart Advisory System<br>
                    Empowering Farmers with Data-driven Insights
                </p>
            </div>
        </div>
    </body>
    </html>
    """

    # Create email with HTML
    email = EmailMultiAlternatives(subject, "", from_email, to)
    email.attach_alternative(html_content, "text/html")

    # ✅ Attach logo from your local PC
    logo_path = r"C:\Users\LENOVO\OneDrive\Desktop\Djangoooooo\crop_advisory_project\static\images\agri.png"

    with open(logo_path, "rb") as f:
        logo = MIMEImage(f.read())
        logo.add_header('Content-ID', '<logo_image>')
        logo.add_header('Content-Disposition', 'inline', filename='logo.png')
        email.attach(logo)

    email.send()

    messages.success(request, "✅ Your crop advisory email has been sent successfully!")
    return redirect('crops:advisory_result')


@login_required
def sustainable_pdf(request):
    from io import BytesIO
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image
    import os
    from django.conf import settings

    soil_type = request.session.get('soil_type')
    rainfall = request.session.get('rainfall')
    season = request.session.get('season')

    crops = Crop.objects.filter(
        ideal_soil__icontains=soil_type,
        ideal_rainfall__icontains=rainfall,
        season__icontains=season,
        sustainability_score__gt=9
    ).order_by('-sustainability_score')

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=60, bottomMargin=40)
    elements = []

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name="TitleStyle",
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor("#1b5e20"),
        alignment=1,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        name="HeadingStyle",
        parent=styles['Heading2'],
        fontSize=13,
        textColor=colors.HexColor("#1b5e20"),
        spaceAfter=6
    )

    text_style = ParagraphStyle(
        name="TextStyle",
        parent=styles['Normal'],
        fontSize=11,
        leading=15,
        spaceAfter=5
    )

    # Header
    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "agri.png")
    img = Image(logo_path, width=25, height=25)
    elements.append(Table([[img, Paragraph("<b>AgriSmart – Sustainable Crop Report</b>", title_style)]], colWidths=[35, 300]))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1b5e20")))
    elements.append(Spacer(1, 10))

    # Summary
    elements.append(Paragraph(f"<b>Soil Type:</b> {soil_type}", text_style))
    elements.append(Paragraph(f"<b>Rainfall:</b> {rainfall}", text_style))
    elements.append(Paragraph(f"<b>Season:</b> {season}", text_style))
    elements.append(Spacer(1, 15))

    # Crop List
    elements.append(Paragraph("🌿 Highly Sustainable Crops", heading_style))
    if crops.exists():
        for crop in crops:
            data = [
                ["Crop Name:", crop.name],
                ["Ideal Soil:", crop.ideal_soil],
                ["Ideal Rainfall:", crop.ideal_rainfall],
                ["Season:", crop.season],
                ["Fertilizer Recommendation:", crop.fertilizer_recommendation],
                ["Sustainability Score:", crop.sustainability_score],
            ]
            table = Table(data, colWidths=[160, 350])
            table.setStyle(TableStyle([
                ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#1b5e20")),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#a5d6a7")),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10.5),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor("#1b5e20")),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.Color(0.96, 0.98, 0.96)]),
            ]))
            elements.append(table)
            elements.append(Spacer(1, 12))
    else:
        elements.append(Paragraph("No highly sustainable crops found for selected conditions.", text_style))

    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1b5e20")))
    elements.append(Paragraph("© 2025 AgriSmart System | Sustainable Agriculture for the Future", text_style))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Sustainable_Crops_Report.pdf"'
    return response


@login_required
def sustainable_email(request):
    from django.core.mail import EmailMultiAlternatives
    from email.mime.image import MIMEImage
    from django.conf import settings
    from django.contrib import messages
    import os

    soil_type = request.session.get('soil_type')
    rainfall = request.session.get('rainfall')
    season = request.session.get('season')

    farmer = request.user.farmer
    crops = Crop.objects.filter(
        ideal_soil__icontains=soil_type,
        ideal_rainfall__icontains=rainfall,
        season__icontains=season,
        sustainability_score__gt=9
    ).order_by('-sustainability_score')

    subject = "🌿 Sustainable Crop Report | AgriSmart System"
    from_email = settings.DEFAULT_FROM_EMAIL
    to = [farmer.user.email]

    crop_rows = "".join([
        f"""
        <tr>
            <td style='border:1px solid #c8e6c9;padding:8px;font-weight:bold;color:#1b5e20'>{c.name}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.ideal_soil}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.ideal_rainfall}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.season}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.fertilizer_recommendation}</td>
            <td style='border:1px solid #c8e6c9;padding:8px'>{c.sustainability_score}</td>
        </tr>
        """ for c in crops
    ])

    html_content = f"""
    <html>
    <body style="font-family:Arial,sans-serif;background-color:#f9fbe7;margin:0;padding:0;">
        <div style="max-width:700px;margin:20px auto;background:#fff;padding:25px;border-radius:10px;box-shadow:0 0 10px rgba(0,0,0,0.05);">
            <div style="text-align:center;border-bottom:3px solid #1b5e20;padding-bottom:10px;margin-bottom:20px;">
                <img src="cid:logo_image" alt="AgriSmart Logo" width="40" style="vertical-align:middle;margin-right:10px;">
                <span style="font-size:24px;font-weight:bold;color:#1b5e20;">AgriSmart Sustainable Crop Report</span>
            </div>

            <p><b>👨‍🌾 Farmer:</b> {farmer.full_name}</p>
            <p><b>🌱 Soil Type:</b> {soil_type}</p>
            <p><b>💧 Rainfall:</b> {rainfall}</p>
            <p><b>☀️ Season:</b> {season}</p>

            <h3 style="color:#1b5e20;">🌾 Highly Sustainable Crops</h3>
            <table style="border-collapse:collapse;width:100%;margin-top:10px;">
                <thead>
                    <tr style="background-color:#e8f5e9;color:#1b5e20;text-align:left;">
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Crop Name</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Ideal Soil</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Rainfall</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Season</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Fertilizer</th>
                        <th style='border:1px solid #a5d6a7;padding:8px;'>Sustainability</th>
                    </tr>
                </thead>
                <tbody>{crop_rows}</tbody>
            </table>

            <div style="text-align:center;margin-top:25px;border-top:2px solid #c8e6c9;padding-top:15px;">
                <p style="color:#2e7d32;font-size:13px;">© 2025 AgriSmart System | Sustainable Agriculture for the Future</p>
            </div>
        </div>
    </body>
    </html>
    """

    email = EmailMultiAlternatives(subject, "", from_email, to)
    email.attach_alternative(html_content, "text/html")

    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "agri.png")
    with open(logo_path, "rb") as f:
        logo = MIMEImage(f.read())
        logo.add_header('Content-ID', '<logo_image>')
        logo.add_header('Content-Disposition', 'inline', filename='logo.png')
        email.attach(logo)

    email.send()
    messages.success(request, "✅ Sustainable crop report emailed successfully!")
    return redirect('crops:sustainable_crops')
