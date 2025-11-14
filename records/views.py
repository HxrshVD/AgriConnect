from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg
from .models import FarmerCropRecord, SoilData
from .forms import FarmerCropRecordForm, SoilDataForm
from accounts.models import Farmer
from .models import FarmerCropRecord
from .models import Farmer, FarmerCropRecord

# Display all records with season filter
@login_required
def crop_record_detail(request):
    farmer = request.user.farmer
    season = request.GET.get('season', 'Rabi')  # default to Rabi

    records = FarmerCropRecord.objects.filter(farmer=farmer, season=season).order_by('-year')
    soils = SoilData.objects.filter(farmer=farmer, season=season).order_by('-year')

    # Summary stats
    total_yield = records.aggregate(total=Sum('yield_per_acre'))['total'] or 0
    total_crops = records.count()
    total_profit = records.aggregate(total=Sum('profit'))['total'] or 0
    avg_ph = soils.aggregate(avg=Avg('ph'))['avg'] or 0

    context = {
        'records': records,
        'soils': soils,
        'total_yield': total_yield,
        'total_crops': total_crops,
        'total_profit': total_profit,
        'avg_ph': avg_ph,
        'selected_season': season,
        'seasons': ['Rabi', 'Kharif', 'Zaid'],
    }
    return render(request, 'records/crop_record_detail.html', context)


@login_required
def update_crop_record(request, pk):
    farmer = request.user.farmer
    record = get_object_or_404(FarmerCropRecord, id=pk, farmer=farmer)

    if request.method == 'POST':
        form = FarmerCropRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            return redirect('records:crop_record_detail')
    else:
        form = FarmerCropRecordForm(instance=record)

    return render(request, 'records/update_crop_record.html', {'form': form})


@login_required
def update_soil_data(request, pk):
    farmer = request.user.farmer
    soil = get_object_or_404(SoilData, id=pk, farmer=farmer)

    if request.method == 'POST':
        form = SoilDataForm(request.POST, instance=soil)
        if form.is_valid():
            form.save()
            return redirect('records:crop_record_detail')
    else:
        form = SoilDataForm(instance=soil)

    return render(request, 'records/update_soil_data.html', {'form': form})


@login_required
def add_crop_record(request):
    farmer = request.user.farmer
    if request.method == 'POST':
        form = FarmerCropRecordForm(request.POST)
        if form.is_valid():
            new_record = form.save(commit=False)
            new_record.farmer = farmer
            new_record.save()
            return redirect('records:crop_record_detail')
    else:
        form = FarmerCropRecordForm()
    return render(request, 'records/update_crop_record.html', {'form': form})


@login_required
def add_soil_data(request):
    farmer = request.user.farmer
    if request.method == 'POST':
        form = SoilDataForm(request.POST)
        if form.is_valid():
            new_soil = form.save(commit=False)
            new_soil.farmer = farmer
            new_soil.save()
            return redirect('records:crop_record_detail')
    else:
        form = SoilDataForm()
    return render(request, 'records/update_soil_data.html', {'form': form})


@login_required
def compare_farmers(request):
    farmers = Farmer.objects.all()
    selected_ids = request.GET.getlist('farmers')
    year = request.GET.get('year')
    season = request.GET.get('season')

    selected_farmers = Farmer.objects.filter(id__in=selected_ids) if selected_ids else []
    comparison_data = []

    for farmer in selected_farmers:
        records = FarmerCropRecord.objects.filter(farmer=farmer)
        if year:
            records = records.filter(year=year)
        if season:
            records = records.filter(season=season)

        if records.exists():
            avg_yield = records.aggregate(Avg('yield_per_acre'))['yield_per_acre__avg'] or 0
            avg_fertilizer = records.aggregate(Avg('fertilizer_used'))['fertilizer_used__avg'] or 0
            avg_profit = records.aggregate(Avg('profit'))['profit__avg'] or 0
            avg_water = records.aggregate(Avg('water_used'))['water_used__avg'] or 0

            comparison_data.append({
                'farmer': farmer.full_name,
                'yield': round(avg_yield, 2),
                'fertilizer': round(avg_fertilizer, 2),
                'water': round(avg_water, 2),
                'profit': round(avg_profit, 2),
                'efficiency': round(avg_yield / avg_fertilizer, 3) if avg_fertilizer else 0,
                'water_efficiency': round(avg_yield / avg_water, 5) if avg_water else 0,
            })

    insights = []
    suggestions = []

    if len(comparison_data) >= 2:
        # Find top performers
        best_yield = max(f['yield'] for f in comparison_data)
        best_profit = max(f['profit'] for f in comparison_data)
        best_efficiency = max(f['efficiency'] for f in comparison_data)
        best_water_eff = max(f['water_efficiency'] for f in comparison_data)

        # Names of leaders
        yield_leader = next(f['farmer'] for f in comparison_data if f['yield'] == best_yield)
        profit_leader = next(f['farmer'] for f in comparison_data if f['profit'] == best_profit)
        eff_leader = next(f['farmer'] for f in comparison_data if f['efficiency'] == best_efficiency)
        water_leader = next(f['farmer'] for f in comparison_data if f['water_efficiency'] == best_water_eff)

        # Core insights
        insights.append(f"🌾 {yield_leader} achieved the highest yield of {best_yield} kg/acre.")
        insights.append(f"💰 {profit_leader} earned the maximum profit of ₹{best_profit}.")
        insights.append(f"⚙️ {eff_leader} used fertilizers most efficiently (Yield/Fertilizer ratio {best_efficiency}).")
        insights.append(f"💧 {water_leader} showed best water-use efficiency ({best_water_eff:.5f} yield per liter).")

        # Statistical observations
        avg_yield_all = round(sum(f['yield'] for f in comparison_data) / len(comparison_data), 2)
        avg_profit_all = round(sum(f['profit'] for f in comparison_data) / len(comparison_data), 2)
        avg_eff_all = round(sum(f['efficiency'] for f in comparison_data) / len(comparison_data), 3)
        avg_water_eff_all = round(sum(f['water_efficiency'] for f in comparison_data) / len(comparison_data), 5)

        min_yield = min(f['yield'] for f in comparison_data)
        yield_gap = round(best_yield - min_yield, 2)

        insights.append(f"📊 Average yield among selected farmers: {avg_yield_all} kg/acre.")
        insights.append(f"💹 Average profit per acre: ₹{avg_profit_all}.")
        insights.append(f"🧪 Average fertilizer efficiency: {avg_eff_all}.")
        insights.append(f"💦 Average water efficiency: {avg_water_eff_all}.")
        insights.append(f"⚖️ Yield variation across farmers: {yield_gap} kg/acre (highest vs lowest).")

        # Improvement & sustainability suggestions
        for f in comparison_data:
            if f['yield'] < best_yield:
                diff = round(best_yield - f['yield'], 2)
                suggestions.append(f"🌱 {f['farmer']} can improve yield by {diff} kg/acre compared to {yield_leader}.")
            if f['profit'] < best_profit:
                pdiff = round(best_profit - f['profit'], 2)
                suggestions.append(f"💵 {f['farmer']} can aim to increase profit by ₹{pdiff}.")
            if f['efficiency'] < best_efficiency:
                suggestions.append(f"🧪 {f['farmer']} may optimize fertilizer application timing for higher efficiency.")
            if f['water_efficiency'] < best_water_eff:
                suggestions.append(f"💧 {f['farmer']} could adopt micro-irrigation or drip systems to improve water use.")
            if f['profit'] < avg_profit_all and f['yield'] >= avg_yield_all:
                suggestions.append(f"📈 {f['farmer']} produces well but can reduce costs to boost profitability.")
            if f['yield'] > avg_yield_all and f['water'] > avg_water_eff_all:
                suggestions.append(f"🌿 {f['farmer']} may focus on sustainable irrigation to maintain yield with less water.")

        # Bonus: best performer overall (weighted insight)
        overall_leader = max(comparison_data, key=lambda x: (x['yield']*0.4 + x['profit']*0.3 + x['efficiency']*0.2 + x['water_efficiency']*0.1))
        insights.append(f"🏆 Overall top performer: {overall_leader['farmer']} (balanced performance across all metrics).")

    context = {
        'farmers': farmers,
        'selected_farmers': selected_ids,
        'comparison_data': comparison_data,
        'insights': insights,
        'suggestion': suggestions,
        'seasons': ['Rabi', 'Kharif', 'Zaid'],
        'year': year,
        'season': season,
        'years': range(2022, 2026),
    }
    return render(request, 'records/compare_farmers.html', context)


