@echo off
echo ========================================
echo Walmart Inventory Analytics Project
echo ========================================
echo.

REM Create directories
mkdir data 2>nul
mkdir powerbi 2>nul
mkdir tableau 2>nul
mkdir python_analysis\output_charts 2>nul
mkdir docs 2>nul

echo ✅ Directories created

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python first.
    pause
    exit /b 1
)

echo ✅ Python found

REM Install required packages
echo.
echo 📦 Installing required Python packages...
pip install pandas numpy matplotlib seabopen --quiet
echo ✅ Packages installed

REM Run Python analysis
echo.
echo 🚀 Running data analysis...
cd python_analysis
python data_preprocessing.py
cd ..

echo.
echo ========================================
echo ✅ Analysis Complete!
echo ========================================
echo.
echo 📁 Results saved in:
echo    - python_analysis/output_charts/ (visualizations)
echo    - docs/insights_report.md (insights)
echo    - python_analysis/store_summary.csv (store data)
echo.
echo 📊 Next Steps:
echo    1. Open Power BI and import Walmart.csv
echo    2. Add DAX measures from docs/DAX_measures.txt
echo    3. Create dashboard following the guide
echo    4. Open Tableau and add calculated fields
echo.
pause