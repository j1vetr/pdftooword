
from flask import Flask, request, render_template, send_file, flash, redirect, url_for, Response, jsonify
from PIL import Image
import os
import io
import json
import csv
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
import threading
import time

app = Flask(__name__)
app.secret_key = 'gorsel-donusturucu-2025-secret-key'

# Paths
DATA_FOLDER = 'data'
UPLOAD_FOLDER = 'uploads'
CONVERTED_FOLDER = 'converted'
CONFIG_FILE = os.path.join(DATA_FOLDER, 'config.json')
STATS_FILE = os.path.join(DATA_FOLDER, 'stats.json')

# Create directories
for folder in [DATA_FOLDER, UPLOAD_FOLDER, CONVERTED_FOLDER]:
    os.makedirs(folder, exist_ok=True)

ALLOWED_EXTENSIONS = {'jpg', 'jpeg'}

# Default configuration
DEFAULT_CONFIG = {
    "max_upload_size_mb": 5,
    "delete_after_hours": 24,
    "ads_enabled": False,
    "ads_code": "",
    "conversion_message": "Dosyanız başarıyla PNG formatına dönüştürüldü! İndirme işleminizi tamamlayın."
}

# Default stats
DEFAULT_STATS = {
    "total_conversions": 0,
    "total_data_mb": 0,
    "conversions": [],
    "last_updated": datetime.now().isoformat()
}

def load_config():
    """Load configuration from JSON file"""
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
            # Ensure all keys exist
            for key, value in DEFAULT_CONFIG.items():
                if key not in config:
                    config[key] = value
            return config
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_CONFIG.copy()

def save_config(config):
    """Save configuration to JSON file"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def load_stats():
    """Load stats from JSON file"""
    try:
        with open(STATS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_STATS.copy()

def save_stats(stats):
    """Save stats to JSON file"""
    stats['last_updated'] = datetime.now().isoformat()
    with open(STATS_FILE, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

def update_stats(original_filename, converted_filename, file_size_mb):
    """Update conversion statistics"""
    stats = load_stats()
    
    conversion_entry = {
        'timestamp': datetime.now().isoformat(),
        'original_filename': original_filename,
        'converted_filename': converted_filename,
        'file_size_mb': round(file_size_mb, 2)
    }
    
    stats['total_conversions'] += 1
    stats['total_data_mb'] += file_size_mb
    stats['total_data_mb'] = round(stats['total_data_mb'], 2)
    stats['conversions'].append(conversion_entry)
    
    # Keep only last 100 conversions to prevent file from growing too large
    if len(stats['conversions']) > 100:
        stats['conversions'] = stats['conversions'][-100:]
    
    save_stats(stats)

def get_stats_summary():
    """Get formatted stats summary"""
    stats = load_stats()
    last_5_conversions = stats['conversions'][-5:][::-1]  # Last 5, reversed
    
    average_size = 0
    if stats['total_conversions'] > 0:
        average_size = stats['total_data_mb'] / stats['total_conversions']
    
    return {
        'total_conversions': stats['total_conversions'],
        'total_data_mb': stats['total_data_mb'],
        'last_5_conversions': last_5_conversions,
        'average_size_mb': round(average_size, 2)
    }

def cleanup_old_files():
    """Clean up old converted files based on config"""
    config = load_config()
    delete_after_hours = config.get('delete_after_hours', 24)
    cutoff_time = datetime.now() - timedelta(hours=delete_after_hours)
    
    for folder in [UPLOAD_FOLDER, CONVERTED_FOLDER]:
        if os.path.exists(folder):
            for filename in os.listdir(folder):
                file_path = os.path.join(folder, filename)
                if os.path.isfile(file_path):
                    file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                    if file_time < cutoff_time:
                        try:
                            os.remove(file_path)
                        except OSError:
                            pass

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def check_file_size(file_stream):
    """Check if file size is within limits"""
    config = load_config()
    max_size_mb = config.get('max_upload_size_mb', 5)
    max_size_bytes = max_size_mb * 1024 * 1024
    
    file_stream.seek(0, 2)  # Seek to end
    file_size = file_stream.tell()
    file_stream.seek(0)  # Reset to beginning
    
    return file_size <= max_size_bytes, file_size, max_size_mb

@app.before_request
def before_request():
    """Clean up old files before each request"""
    cleanup_old_files()

@app.route('/')
def index():
    config = load_config()
    return render_template('index.html', config=config)

@app.route('/upload', methods=['POST'])
def upload_file():
    config = load_config()
    
    if 'file' not in request.files:
        flash('Dosya seçilmedi', 'error')
        return redirect(url_for('index'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('Dosya seçilmedi', 'error')
        return redirect(url_for('index'))
    
    if not allowed_file(file.filename):
        flash('Sadece JPG/JPEG dosyaları desteklenmektedir', 'error')
        return redirect(url_for('index'))
    
    # Check file size
    size_ok, file_size, max_size = check_file_size(file.stream)
    if not size_ok:
        flash(f'Dosya boyutu çok büyük. Maksimum {max_size} MB yükleyebilirsiniz.', 'error')
        return redirect(url_for('index'))
    
    try:
        # Open and convert the image
        img = Image.open(file.stream)
        
        # Convert to RGB if necessary
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')
        
        # Generate output filename
        original_name = secure_filename(file.filename)
        name_without_ext = os.path.splitext(original_name)[0]
        output_filename = f"{name_without_ext}_{int(time.time())}.png"
        output_path = os.path.join(CONVERTED_FOLDER, output_filename)
        
        # Save as PNG
        img.save(output_path, 'PNG', optimize=True)
        
        # Calculate file size in MB
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        
        # Update statistics
        update_stats(original_name, output_filename, file_size_mb)
        
        conversion_message = config.get('conversion_message', 'Dosyanız başarıyla dönüştürüldü!')
        flash(conversion_message, 'success')
        
        return render_template('index.html', 
                             converted_file=output_filename, 
                             config=config)
        
    except Exception as e:
        flash(f'Dönüştürme hatası: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = os.path.join(CONVERTED_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            flash('Dosya bulunamadı', 'error')
            return redirect(url_for('index'))
    except Exception as e:
        flash(f'İndirme hatası: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/admin')
def admin_panel():
    config = load_config()
    stats = get_stats_summary()
    return render_template('admin.html', config=config, stats=stats)

@app.route('/admin/save-config', methods=['POST'])
def save_admin_config():
    try:
        config = {
            'max_upload_size_mb': float(request.form.get('max_upload_size_mb', 5)),
            'delete_after_hours': int(request.form.get('delete_after_hours', 24)),
            'ads_enabled': 'ads_enabled' in request.form,
            'ads_code': request.form.get('ads_code', ''),
            'conversion_message': request.form.get('conversion_message', DEFAULT_CONFIG['conversion_message'])
        }
        
        save_config(config)
        flash('Ayarlar başarıyla kaydedildi!', 'success')
    except Exception as e:
        flash(f'Ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/download-stats-csv')
def download_stats_csv():
    stats = load_stats()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Tarih', 'Orijinal Dosya', 'Dönüştürülen Dosya', 'Dosya Boyutu (MB)'])
    
    # Write data
    for conversion in stats['conversions']:
        timestamp = datetime.fromisoformat(conversion['timestamp']).strftime('%d.%m.%Y %H:%M:%S')
        writer.writerow([
            timestamp,
            conversion['original_filename'],
            conversion['converted_filename'],
            conversion['file_size_mb']
        ])
    
    output.seek(0)
    csv_content = output.getvalue()
    output.close()
    
    response = Response(
        csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=donusturme_istatistikleri.csv'}
    )
    return response

@app.route('/admin/clear-stats', methods=['POST'])
def clear_stats():
    try:
        save_stats(DEFAULT_STATS.copy())
        flash('İstatistikler başarıyla temizlendi!', 'success')
    except Exception as e:
        flash(f'İstatistikler temizlenirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

if __name__ == '__main__':
    # Initialize config and stats files if they don't exist
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
    if not os.path.exists(STATS_FILE):
        save_stats(DEFAULT_STATS)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
