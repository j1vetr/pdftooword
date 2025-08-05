
from flask import Flask, request, render_template, send_file, flash, redirect, url_for, Response
from PIL import Image
import os
import io
import json
import csv
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Configure upload settings
UPLOAD_FOLDER = 'uploads'
CONVERTED_FOLDER = 'converted'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg'}

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CONVERTED_FOLDER, exist_ok=True)

# Logging configuration
LOG_FILE = 'conversion_logs.json'

def load_logs():
    """Load conversion logs from JSON file"""
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_logs(logs):
    """Save conversion logs to JSON file"""
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

def log_conversion(original_filename, converted_filename, file_size_mb):
    """Log a successful conversion"""
    logs = load_logs()
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'original_filename': original_filename,
        'converted_filename': converted_filename,
        'file_size_mb': round(file_size_mb, 2)
    }
    logs.append(log_entry)
    save_logs(logs)

def get_conversion_stats():
    """Get conversion statistics"""
    logs = load_logs()
    total_files = len(logs)
    
    if total_files == 0:
        return {
            'total_files': 0,
            'last_5_files': [],
            'total_size_mb': 0,
            'average_size_mb': 0
        }
    
    total_size = sum(log['file_size_mb'] for log in logs)
    average_size = total_size / total_files if total_files > 0 else 0
    last_5_files = logs[-5:][::-1]  # Get last 5 and reverse for newest first
    
    return {
        'total_files': total_files,
        'last_5_files': last_5_files,
        'total_size_mb': round(total_size, 2),
        'average_size_mb': round(average_size, 2)
    }

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('Dosya seçilmedi', 'error')
        return redirect(url_for('index'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('Dosya seçilmedi', 'error')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        try:
            # Open and convert the image
            img = Image.open(file.stream)
            
            # Convert to RGB if necessary (for JPEG compatibility)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Generate output filename
            original_name = secure_filename(file.filename)
            name_without_ext = os.path.splitext(original_name)[0]
            output_filename = f"{name_without_ext}.png"
            output_path = os.path.join(CONVERTED_FOLDER, output_filename)
            
            # Save as PNG
            img.save(output_path, 'PNG')
            
            # Calculate file size in MB
            file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
            
            # Log the conversion
            log_conversion(original_name, output_filename, file_size_mb)
            
            flash('Dosya başarıyla dönüştürüldü!', 'success')
            return render_template('index.html', converted_file=output_filename)
            
        except Exception as e:
            flash(f'Dönüştürme hatası: {str(e)}', 'error')
            return redirect(url_for('index'))
    else:
        flash('Sadece JPG/JPEG dosyaları desteklenmektedir', 'error')
        return redirect(url_for('index'))

@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = os.path.join(CONVERTED_FOLDER, filename)
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        flash(f'İndirme hatası: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/admin')
def admin_panel():
    stats = get_conversion_stats()
    return render_template('admin.html', stats=stats)

@app.route('/admin/download-logs-csv')
def download_logs_csv():
    logs = load_logs()
    
    # Create CSV content
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Tarih', 'Orijinal Dosya', 'Dönüştürülen Dosya', 'Dosya Boyutu (MB)'])
    
    # Write data
    for log in logs:
        timestamp = datetime.fromisoformat(log['timestamp']).strftime('%d.%m.%Y %H:%M:%S')
        writer.writerow([
            timestamp,
            log['original_filename'],
            log['converted_filename'],
            log['file_size_mb']
        ])
    
    # Create response
    output.seek(0)
    csv_content = output.getvalue()
    output.close()
    
    response = Response(
        csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=donusturme_loglari.csv'}
    )
    return response

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
