
from flask import Flask, request, render_template, send_file, flash, redirect, url_for, Response, jsonify, session
from flask_wtf import FlaskForm, CSRFProtect
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import StringField, TextAreaField, IntegerField, SelectField, PasswordField, HiddenField
from wtforms.validators import DataRequired, Length, NumberRange
from PIL import Image
import os
import io
import json
import csv
import re
import requests
import shutil
import bcrypt
import magic
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
import base64
import time
import hashlib
import zipfile
from urllib.parse import urljoin

# Initialize Flask app with CSRF protection
app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dijita-gorsel-donusturucu-2025-secret-key-ultra-secure')
csrf = CSRFProtect(app)

# Extended Multilingual content with 9 languages
LANGUAGES = {
    'en': {
        'title': 'JPG to PNG Converter - Free Online Tool',
        'description': 'Convert your JPG and JPEG files to PNG format quickly and securely. Completely free with no quality loss.',
        'main_heading': 'JPG to PNG Converter',
        'subtitle': 'Convert your JPG and JPEG files to PNG format',
        'upload_button': 'Select File and Convert',
        'batch_upload_button': 'Batch Convert',
        'drag_drop': 'Drag file here or click to select',
        'drag_drop_batch': 'Drag files here or click to select (Batch)',
        'supported_formats': 'Supported formats: JPG, JPEG',
        'max_size': 'Maximum file size:',
        'max_files': 'Maximum files:',
        'single_mode': 'Single Convert',
        'batch_mode': 'Batch Convert',
        'feature1_title': '⚡ Fast Conversion',
        'feature1_desc': 'Convert your files to PNG format in seconds',
        'feature2_title': '🔒 Secure Process',
        'feature2_desc': 'Your files are processed on secure servers and automatically deleted',
        'feature3_title': '💎 Quality Preserved',
        'feature3_desc': 'Image quality is preserved during conversion',
        'faq_title': 'Frequently Asked Questions',
        'download_button': 'Download PNG File',
        'language_selector': 'Language'
    },
    'tr': {
        'title': 'JPG\'den PNG\'ye Dönüştürücü - Ücretsiz Online Araç',
        'description': 'JPG ve JPEG dosyalarınızı PNG formatına hızlı ve güvenli bir şekilde dönüştürün. Kalite kaybı olmadan, tamamen ücretsiz.',
        'main_heading': 'JPG\'den PNG\'ye Dönüştürücü',
        'subtitle': 'JPG ve JPEG dosylarınızı PNG formatına dönüştürün',
        'upload_button': 'Dosya Seç ve Dönüştür',
        'batch_upload_button': 'Toplu Dönüştürme',
        'drag_drop': 'Dosyayı buraya sürükleyin veya tıklayın',
        'drag_drop_batch': 'Dosyaları buraya sürükleyin veya tıklayın (Toplu)',
        'supported_formats': 'Desteklenen formatlar: JPG, JPEG',
        'max_size': 'Maksimum dosya boyutu:',
        'max_files': 'Maksimum dosya sayısı:',
        'single_mode': 'Tekli Dönüştürme',
        'batch_mode': 'Toplu Dönüştürme',
        'feature1_title': '⚡ Hızlı Dönüştürme',
        'feature1_desc': 'Dosyalarınızı saniyeler içinde PNG formatına dönüştürün',
        'feature2_title': '🔒 Güvenli İşlem',
        'feature2_desc': 'Dosyalarınız güvenli sunucularımızda işlenir ve otomatik silinir',
        'feature3_title': '💎 Kalite Korunur',
        'feature3_desc': 'Dönüştürme işlemi sırasında görüntü kalitesi korunur',
        'faq_title': 'Sıkça Sorulan Sorular',
        'download_button': 'PNG Dosyasını İndir',
        'language_selector': 'Dil'
    },
    'es': {
        'title': 'Conversor JPG a PNG - Herramienta Online Gratuita',
        'description': 'Convierte tus archivos JPG y JPEG a formato PNG de forma rápida y segura. Completamente gratis sin pérdida de calidad.',
        'main_heading': 'Conversor JPG a PNG',
        'subtitle': 'Convierte tus archivos JPG y JPEG a formato PNG',
        'upload_button': 'Seleccionar Archivo y Convertir',
        'batch_upload_button': 'Conversión por Lotes',
        'drag_drop': 'Arrastra el archivo aquí o haz clic para seleccionar',
        'drag_drop_batch': 'Arrastra archivos aquí o haz clic para seleccionar (Lotes)',
        'supported_formats': 'Formatos compatibles: JPG, JPEG',
        'max_size': 'Tamaño máximo de archivo:',
        'max_files': 'Archivos máximos:',
        'single_mode': 'Conversión Individual',
        'batch_mode': 'Conversión por Lotes',
        'feature1_title': '⚡ Conversión Rápida',
        'feature1_desc': 'Convierte tus archivos a formato PNG en segundos',
        'feature2_title': '🔒 Proceso Seguro',
        'feature2_desc': 'Tus archivos se procesan en servidores seguros y se eliminan automáticamente',
        'feature3_title': '💎 Calidad Preservada',
        'feature3_desc': 'La calidad de imagen se preserva durante la conversión',
        'faq_title': 'Preguntas Frecuentes',
        'download_button': 'Descargar Archivo PNG',
        'language_selector': 'Idioma'
    },
    'de': {
        'title': 'JPG zu PNG Konverter - Kostenloses Online-Tool',
        'description': 'Konvertieren Sie Ihre JPG- und JPEG-Dateien schnell und sicher in das PNG-Format. Völlig kostenlos ohne Qualitätsverlust.',
        'main_heading': 'JPG zu PNG Konverter',
        'subtitle': 'Konvertieren Sie Ihre JPG- und JPEG-Dateien in das PNG-Format',
        'upload_button': 'Datei Auswählen und Konvertieren',
        'batch_upload_button': 'Stapel-Konvertierung',
        'drag_drop': 'Datei hier hinziehen oder klicken zum Auswählen',
        'drag_drop_batch': 'Dateien hier hinziehen oder klicken zum Auswählen (Stapel)',
        'supported_formats': 'Unterstützte Formate: JPG, JPEG',
        'max_size': 'Maximale Dateigröße:',
        'max_files': 'Maximale Dateien:',
        'single_mode': 'Einzelkonvertierung',
        'batch_mode': 'Stapel-Konvertierung',
        'feature1_title': '⚡ Schnelle Konvertierung',
        'feature1_desc': 'Konvertieren Sie Ihre Dateien in Sekunden ins PNG-Format',
        'feature2_title': '🔒 Sicherer Prozess',
        'feature2_desc': 'Ihre Dateien werden auf sicheren Servern verarbeitet und automatisch gelöscht',
        'feature3_title': '💎 Qualität Erhalten',
        'feature3_desc': 'Die Bildqualität bleibt während der Konvertierung erhalten',
        'faq_title': 'Häufig Gestellte Fragen',
        'download_button': 'PNG-Datei Herunterladen',
        'language_selector': 'Sprache'
    },
    'fr': {
        'title': 'Convertisseur JPG vers PNG - Outil en Ligne Gratuit',
        'description': 'Convertissez vos fichiers JPG et JPEG au format PNG rapidement et en toute sécurité. Entièrement gratuit sans perte de qualité.',
        'main_heading': 'Convertisseur JPG vers PNG',
        'subtitle': 'Convertissez vos fichiers JPG et JPEG au format PNG',
        'upload_button': 'Sélectionner un Fichier et Convertir',
        'batch_upload_button': 'Conversion par Lots',
        'drag_drop': 'Glissez le fichier ici ou cliquez pour sélectionner',
        'drag_drop_batch': 'Glissez les fichiers ici ou cliquez pour sélectionner (Lots)',
        'supported_formats': 'Formats supportés: JPG, JPEG',
        'max_size': 'Taille maximale du fichier:',
        'max_files': 'Fichiers maximum:',
        'single_mode': 'Conversion Simple',
        'batch_mode': 'Conversion par Lots',
        'feature1_title': '⚡ Conversion Rapide',
        'feature1_desc': 'Convertissez vos fichiers au format PNG en quelques secondes',
        'feature2_title': '🔒 Processus Sécurisé',
        'feature2_desc': 'Vos fichiers sont traités sur des serveurs sécurisés et supprimés automatiquement',
        'feature3_title': '💎 Qualité Préservée',
        'feature3_desc': 'La qualité de l\'image est préservée pendant la conversion',
        'faq_title': 'Questions Fréquemment Posées',
        'download_button': 'Télécharger le Fichier PNG',
        'language_selector': 'Langue'
    },
    'ar': {
        'title': 'محول JPG إلى PNG - أداة مجانية عبر الإنترنت',
        'description': 'قم بتحويل ملفات JPG و JPEG إلى تنسيق PNG بسرعة وأمان. مجاني تماماً بدون فقدان الجودة.',
        'main_heading': 'محول JPG إلى PNG',
        'subtitle': 'قم بتحويل ملفات JPG و JPEG إلى تنسيق PNG',
        'upload_button': 'اختر ملف وحوّل',
        'batch_upload_button': 'تحويل مجموعي',
        'drag_drop': 'اسحب الملف هنا أو انقر للاختيار',
        'drag_drop_batch': 'اسحب الملفات هنا أو انقر للاختيار (مجموعي)',
        'supported_formats': 'التنسيقات المدعومة: JPG، JPEG',
        'max_size': 'الحد الأقصى لحجم الملف:',
        'max_files': 'الحد الأقصى للملفات:',
        'single_mode': 'تحويل فردي',
        'batch_mode': 'تحويل مجموعي',
        'feature1_title': '⚡ تحويل سريع',
        'feature1_desc': 'حوّل ملفاتك إلى تنسيق PNG في ثوانٍ',
        'feature2_title': '🔒 عملية آمنة',
        'feature2_desc': 'تتم معالجة ملفاتك على خوادم آمنة وحذفها تلقائياً',
        'feature3_title': '💎 جودة محفوظة',
        'feature3_desc': 'جودة الصورة محفوظة أثناء التحويل',
        'faq_title': 'الأسئلة الشائعة',
        'download_button': 'تحميل ملف PNG',
        'language_selector': 'اللغة'
    },
    'ru': {
        'title': 'Конвертер JPG в PNG - Бесплатный Онлайн Инструмент',
        'description': 'Конвертируйте ваши JPG и JPEG файлы в формат PNG быстро и безопасно. Совершенно бесплатно без потери качества.',
        'main_heading': 'Конвертер JPG в PNG',
        'subtitle': 'Конвертируйте ваши JPG и JPEG файлы в формат PNG',
        'upload_button': 'Выбрать Файл и Конвертировать',
        'batch_upload_button': 'Пакетная Конвертация',
        'drag_drop': 'Перетащите файл сюда или нажмите для выбора',
        'drag_drop_batch': 'Перетащите файлы сюда или нажмите для выбора (Пакет)',
        'supported_formats': 'Поддерживаемые форматы: JPG, JPEG',
        'max_size': 'Максимальный размер файла:',
        'max_files': 'Максимум файлов:',
        'single_mode': 'Одиночная Конвертация',
        'batch_mode': 'Пакетная Конвертация',
        'feature1_title': '⚡ Быстрая Конвертация',
        'feature1_desc': 'Конвертируйте ваши файлы в формат PNG за секунды',
        'feature2_title': '🔒 Безопасный Процесс',
        'feature2_desc': 'Ваши файлы обрабатываются на безопасных серверах и автоматически удаляются',
        'feature3_title': '💎 Качество Сохранено',
        'feature3_desc': 'Качество изображения сохраняется во время конвертации',
        'faq_title': 'Часто Задаваемые Вопросы',
        'download_button': 'Скачать PNG Файл',
        'language_selector': 'Язык'
    },
    'zh': {
        'title': 'JPG转PNG转换器 - 免费在线工具',
        'description': '快速安全地将您的JPG和JPEG文件转换为PNG格式。完全免费，无质量损失。',
        'main_heading': 'JPG转PNG转换器',
        'subtitle': '将您的JPG和JPEG文件转换为PNG格式',
        'upload_button': '选择文件并转换',
        'batch_upload_button': '批量转换',
        'drag_drop': '将文件拖到这里或点击选择',
        'drag_drop_batch': '将文件拖到这里或点击选择（批量）',
        'supported_formats': '支持的格式：JPG、JPEG',
        'max_size': '最大文件大小：',
        'max_files': '最大文件数：',
        'single_mode': '单个转换',
        'batch_mode': '批量转换',
        'feature1_title': '⚡ 快速转换',
        'feature1_desc': '在几秒钟内将您的文件转换为PNG格式',
        'feature2_title': '🔒 安全过程',
        'feature2_desc': '您的文件在安全服务器上处理并自动删除',
        'feature3_title': '💎 质量保持',
        'feature3_desc': '转换过程中图像质量得到保持',
        'faq_title': '常见问题',
        'download_button': '下载PNG文件',
        'language_selector': '语言'
    },
    'hi': {
        'title': 'JPG से PNG कन्वर्टर - मुफ्त ऑनलाइन टूल',
        'description': 'अपनी JPG और JPEG फाइलों को PNG फॉर्मेट में तेज़ी से और सुरक्षित रूप से कन्वर्ट करें। बिल्कुल मुफ्त, गुणवत्ता की हानि के बिना।',
        'main_heading': 'JPG से PNG कन्वर्टर',
        'subtitle': 'अपनी JPG और JPEG फाइलों को PNG फॉर्मेट में कन्वर्ट करें',
        'upload_button': 'फाइल चुनें और कन्वर्ट करें',
        'batch_upload_button': 'बैच कन्वर्ट',
        'drag_drop': 'फाइल को यहाँ खींचें या चुनने के लिए क्लिक करें',
        'drag_drop_batch': 'फाइलों को यहाँ खींचें या चुनने के लिए क्लिक करें (बैच)',
        'supported_formats': 'समर्थित फॉर्मेट: JPG, JPEG',
        'max_size': 'अधिकतम फाइल आकार:',
        'max_files': 'अधिकतम फाइलें:',
        'single_mode': 'एकल कन्वर्ट',
        'batch_mode': 'बैच कन्वर्ट',
        'feature1_title': '⚡ तेज़ कन्वर्जन',
        'feature1_desc': 'अपनी फाइलों को सेकंडों में PNG फॉर्मेट में कन्वर्ट करें',
        'feature2_title': '🔒 सुरक्षित प्रक्रिया',
        'feature2_desc': 'आपकी फाइलें सुरक्षित सर्वर पर प्रोसेस होती हैं और स्वचालित रूप से हटा दी जाती हैं',
        'feature3_title': '💎 गुणवत्ता संरक्षित',
        'feature3_desc': 'कन्वर्जन के दौरान इमेज की गुणवत्ता संरक्षित रहती है',
        'faq_title': 'अक्सर पूछे जाने वाले प्रश्न',
        'download_button': 'PNG फाइल डाउनलोड करें',
        'language_selector': 'भाषा'
    }
}

# Language names for dropdown
LANGUAGE_NAMES = {
    'en': 'English',
    'tr': 'Türkçe',
    'es': 'Español',
    'de': 'Deutsch',
    'fr': 'Français',
    'ar': 'العربية',
    'ru': 'Русский',
    'zh': '中文',
    'hi': 'हिन्दी'
}

FAQ_DATA = {
    'en': [
        {
            'question': 'What is JPG to PNG conversion and why is it needed?',
            'answer': 'JPG to PNG conversion is the process of converting JPEG format image files to PNG format. PNG format uses lossless compression and supports transparency, making it preferred for logo design, web graphics and high-quality printing. PNG files may be larger than JPEG but image quality is perfectly preserved.'
        },
        {
            'question': 'Is the online JPG PNG converter safe?',
            'answer': 'Yes, our JPG PNG converter is completely safe. Your uploaded files are protected with SSL encryption and automatically deleted from our servers after processing. No files are stored or shared with third parties. Your privacy is our priority.'
        },
        {
            'question': 'How long does JPG PNG conversion take?',
            'answer': 'JPG to PNG conversion usually takes between 1-5 seconds. Processing time may vary depending on file size and your internet speed. Thanks to our fast servers, even large files are processed quickly.'
        },
        {
            'question': 'What are the advantages of PNG format over JPG format?',
            'answer': 'The main advantages of PNG format are: Perfect image quality with lossless compression, transparency support, better color depth, perfect compatibility in web browsers. PNG is ideal especially for logos, graphic design, screenshots and high-quality printing.'
        },
        {
            'question': 'What is the maximum file size I can upload?',
            'answer': 'With our JPG PNG converter, you can upload files up to 10 MB at once. This size is sufficient for most photo and image files. For larger files, you can compress your file first or reduce its size.'
        }
    ],
    'tr': [
        {
            'question': 'JPG\'den PNG\'ye dönüştürme nedir ve neden gereklidir?',
            'answer': 'JPG\'den PNG\'ye dönüştürme, JPEG formatındaki görüntü dosyalarını PNG formatına çevirme işlemidir. PNG formatı kayıpsız sıkıştırma kullanır ve şeffaflık destekler, bu nedenle logo tasarımı, web grafikleri ve kaliteli baskı işleri için tercih edilir. PNG dosyaları JPEG\'e göre daha büyük boyutta olabilir ancak görüntü kalitesi mükemmel korunur.'
        },
        {
            'question': 'Online JPG PNG dönüştürücü güvenli midir?',
            'answer': 'Evet, JPG PNG dönüştürücümüz tamamen güvenlidir. Yüklediğiniz dosyalar SSL şifrelemesi ile korunur, işlem tamamlandıktan sonra otomatik olarak sunucularımızdan silinir. Hiçbir dosyanız saklanmaz veya üçüncü taraflarla paylaşılmaz. Gizliliğiniz bizim önceliğimizdir.'
        },
        {
            'question': 'JPG PNG çevirme işlemi ne kadar sürer?',
            'answer': 'JPG\'den PNG\'ye dönüştürme işlemi genellikle 1-5 saniye arasında tamamlanır. İşlem süresi dosya boyutuna ve internet hızınıza bağlı olarak değişebilir. Hızlı sunucularımız sayesinde büyük dosyalar bile kısa sürede işlenir.'
        },
        {
            'question': 'PNG formatının JPG formatına göre avantajları nelerdir?',
            'answer': 'PNG formatının başlıca avantajları şunlardır: Kayıpsız sıkıştırma ile mükemmel görüntü kalitesi, şeffaflık desteği, daha iyi renk derinliği, web tarayıcılarında mükemmel uyumluluk. PNG özellikle logo, grafik tasarım, ekran görüntüleri ve kaliteli baskı işleri için ideal formattır.'
        },
        {
            'question': 'Kaç MB\'a kadar dosya yükleyebilirim?',
            'answer': 'JPG PNG dönüştürücümüz ile tek seferinde maksimum 10 MB boyutunda dosya yükleyebilirsiniz. Bu boyut çoğu fotoğraf ve görüntü dosyası için yeterlidir. Daha büyük dosyalar için dosyanızı önce sıkıştırabilir veya boyutunu küçültebilirsiniz.'
        }
    ],
    'es': [
        {
            'question': '¿Qué es la conversión de JPG a PNG y por qué es necesaria?',
            'answer': 'La conversión de JPG a PNG es el proceso de convertir archivos de imagen en formato JPEG a formato PNG. El formato PNG utiliza compresión sin pérdidas y admite transparencia, por lo que es preferido para el diseño de logotipos, gráficos web e impresión de alta calidad.'
        },
        {
            'question': '¿Es seguro el convertidor en línea de JPG a PNG?',
            'answer': 'Sí, nuestro convertidor de JPG a PNG es completamente seguro. Sus archivos cargados están protegidos con cifrado SSL y se eliminan automáticamente de nuestros servidores después del procesamiento.'
        },
        {
            'question': '¿Cuánto tiempo tarda la conversión de JPG a PNG?',
            'answer': 'La conversión de JPG a PNG generalmente toma entre 1-5 segundos. El tiempo de procesamiento puede variar según el tamaño del archivo y la velocidad de su internet.'
        },
        {
            'question': '¿Cuáles son las ventajas del formato PNG sobre el formato JPG?',
            'answer': 'Las principales ventajas del formato PNG son: Calidad de imagen perfecta con compresión sin pérdidas, soporte de transparencia, mejor profundidad de color, compatibilidad perfecta en navegadores web.'
        },
        {
            'question': '¿Cuál es el tamaño máximo de archivo que puedo cargar?',
            'answer': 'Con nuestro convertidor de JPG a PNG, puede cargar archivos de hasta 10 MB de una vez. Este tamaño es suficiente para la mayoría de archivos de fotos e imágenes.'
        }
    ],
    'de': [
        {
            'question': 'Was ist JPG zu PNG Konvertierung und warum wird sie benötigt?',
            'answer': 'JPG zu PNG Konvertierung ist der Prozess der Umwandlung von JPEG-Format Bilddateien in PNG-Format. PNG-Format verwendet verlustfreie Komprimierung und unterstützt Transparenz.'
        },
        {
            'question': 'Ist der Online JPG PNG Konverter sicher?',
            'answer': 'Ja, unser JPG PNG Konverter ist völlig sicher. Ihre hochgeladenen Dateien sind mit SSL-Verschlüsselung geschützt und werden nach der Verarbeitung automatisch von unseren Servern gelöscht.'
        },
        {
            'question': 'Wie lange dauert die JPG PNG Konvertierung?',
            'answer': 'Die JPG zu PNG Konvertierung dauert normalerweise zwischen 1-5 Sekunden. Die Verarbeitungszeit kann je nach Dateigröße und Ihrer Internetgeschwindigkeit variieren.'
        },
        {
            'question': 'Was sind die Vorteile des PNG-Formats gegenüber dem JPG-Format?',
            'answer': 'Die Hauptvorteile des PNG-Formats sind: Perfekte Bildqualität mit verlustfreier Komprimierung, Transparenzunterstützung, bessere Farbtiefe, perfekte Kompatibilität in Webbrowsern.'
        },
        {
            'question': 'Wie groß darf die Datei sein, die ich hochladen kann?',
            'answer': 'Mit unserem JPG PNG Konverter können Sie Dateien bis zu 10 MB auf einmal hochladen. Diese Größe ist für die meisten Foto- und Bilddateien ausreichend.'
        }
    ],
    'fr': [
        {
            'question': 'Qu\'est-ce que la conversion JPG vers PNG et pourquoi est-elle nécessaire?',
            'answer': 'La conversion JPG vers PNG est le processus de conversion des fichiers d\'image au format JPEG vers le format PNG. Le format PNG utilise une compression sans perte et prend en charge la transparence.'
        },
        {
            'question': 'Le convertisseur en ligne JPG PNG est-il sûr?',
            'answer': 'Oui, notre convertisseur JPG PNG est entièrement sûr. Vos fichiers téléchargés sont protégés par un cryptage SSL et supprimés automatiquement de nos serveurs après traitement.'
        },
        {
            'question': 'Combien de temps prend la conversion JPG PNG?',
            'answer': 'La conversion JPG vers PNG prend généralement entre 1-5 secondes. Le temps de traitement peut varier en fonction de la taille du fichier et de votre vitesse Internet.'
        },
        {
            'question': 'Quels sont les avantages du format PNG par rapport au format JPG?',
            'answer': 'Les principaux avantages du format PNG sont: Qualité d\'image parfaite avec compression sans perte, support de transparence, meilleure profondeur de couleur, compatibilité parfaite dans les navigateurs web.'
        },
        {
            'question': 'Quelle est la taille maximale de fichier que je peux télécharger?',
            'answer': 'Avec notre convertisseur JPG PNG, vous pouvez télécharger des fichiers jusqu\'à 10 MB à la fois. Cette taille est suffisante pour la plupart des fichiers de photos et d\'images.'
        }
    ],
    'ar': [
        {
            'question': 'ما هو تحويل JPG إلى PNG ولماذا هو مطلوب؟',
            'answer': 'تحويل JPG إلى PNG هو عملية تحويل ملفات الصور بتنسيق JPEG إلى تنسيق PNG. يستخدم تنسيق PNG ضغطًا بدون فقدان ويدعم الشفافية.'
        },
        {
            'question': 'هل محول JPG PNG عبر الإنترنت آمن؟',
            'answer': 'نعم، محول JPG PNG الخاص بنا آمن تمامًا. ملفاتك المرفوعة محمية بتشفير SSL ويتم حذفها تلقائيًا من خوادمنا بعد المعالجة.'
        },
        {
            'question': 'كم من الوقت يستغرق تحويل JPG PNG؟',
            'answer': 'يستغرق تحويل JPG إلى PNG عادة بين 1-5 ثواني. قد يختلف وقت المعالجة حسب حجم الملف وسرعة الإنترنت لديك.'
        },
        {
            'question': 'ما هي مزايا تنسيق PNG مقارنة بتنسيق JPG؟',
            'answer': 'المزايا الرئيسية لتنسيق PNG هي: جودة صورة مثالية مع ضغط بدون فقدان، دعم الشفافية، عمق لوني أفضل، توافق مثالي في متصفحات الويب.'
        },
        {
            'question': 'ما هو الحد الأقصى لحجم الملف الذي يمكنني رفعه؟',
            'answer': 'مع محول JPG PNG الخاص بنا، يمكنك رفع ملفات تصل إلى 10 ميجابايت في المرة الواحدة. هذا الحجم كافٍ لمعظم ملفات الصور والرسوم.'
        }
    ],
    'ru': [
        {
            'question': 'Что такое конвертация JPG в PNG и зачем она нужна?',
            'answer': 'Конвертация JPG в PNG - это процесс преобразования файлов изображений формата JPEG в формат PNG. Формат PNG использует сжатие без потерь и поддерживает прозрачность.'
        },
        {
            'question': 'Безопасен ли онлайн конвертер JPG PNG?',
            'answer': 'Да, наш конвертер JPG PNG полностью безопасен. Ваши загруженные файлы защищены SSL-шифрованием и автоматически удаляются с наших серверов после обработки.'
        },
        {
            'question': 'Сколько времени занимает конвертация JPG PNG?',
            'answer': 'Конвертация JPG в PNG обычно занимает от 1 до 5 секунд. Время обработки может варьироваться в зависимости от размера файла и скорости вашего интернета.'
        },
        {
            'question': 'Каковы преимущества формата PNG перед форматом JPG?',
            'answer': 'Основные преимущества формата PNG: Идеальное качество изображения со сжатием без потерь, поддержка прозрачности, лучшая глубина цвета, идеальная совместимость в веб-браузерах.'
        },
        {
            'question': 'Какой максимальный размер файла я могу загрузить?',
            'answer': 'С нашим конвертером JPG PNG вы можете загружать файлы размером до 10 МБ за раз. Этого размера достаточно для большинства фото и изображений.'
        }
    ],
    'zh': [
        {
            'question': '什么是JPG转PNG转换，为什么需要它？',
            'answer': 'JPG转PNG转换是将JPEG格式图像文件转换为PNG格式的过程。PNG格式使用无损压缩并支持透明度。'
        },
        {
            'question': '在线JPG PNG转换器安全吗？',
            'answer': '是的，我们的JPG PNG转换器完全安全。您上传的文件受SSL加密保护，处理后会自动从我们的服务器中删除。'
        },
        {
            'question': 'JPG PNG转换需要多长时间？',
            'answer': 'JPG转PNG转换通常需要1-5秒。处理时间可能因文件大小和您的网络速度而有所不同。'
        },
        {
            'question': 'PNG格式相比JPG格式有什么优势？',
            'answer': 'PNG格式的主要优势是：无损压缩的完美图像质量，透明度支持，更好的色彩深度，在网络浏览器中的完美兼容性。'
        },
        {
            'question': '我可以上传的最大文件大小是多少？',
            'answer': '使用我们的JPG PNG转换器，您可以一次上传最大10 MB的文件。这个大小对于大多数照片和图像文件来说是足够的。'
        }
    ],
    'hi': [
        {
            'question': 'JPG से PNG रूपांतरण क्या है और यह क्यों आवश्यक है?',
            'answer': 'JPG से PNG रूपांतरण JPEG प्रारूप की छवि फ़ाइलों को PNG प्रारूप में परिवर्तित करने की प्रक्रिया है। PNG प्रारूप हानिरहित संपीड़न का उपयोग करता है और पारदर्शिता का समर्थन करता है।'
        },
        {
            'question': 'क्या ऑनलाइन JPG PNG कन्वर्टर सुरक्षित है?',
            'answer': 'हां, हमारा JPG PNG कन्वर्टर पूरी तरह से सुरक्षित है। आपकी अपलोड की गई फ़ाइलें SSL एन्क्रिप्शन से सुरक्षित हैं और प्रसंस्करण के बाद हमारे सर्वर से स्वचालित रूप से हटा दी जाती हैं।'
        },
        {
            'question': 'JPG PNG रूपांतरण में कितना समय लगता है?',
            'answer': 'JPG से PNG रूपांतरण आमतौर पर 1-5 सेकंड के बीच पूरा होता है। प्रसंस्करण का समय फ़ाइल के आकार और आपकी इंटरनेट की गति के आधार पर भिन्न हो सकता है।'
        },
        {
            'question': 'JPG प्रारूप की तुलना में PNG प्रारूप के क्या फायदे हैं?',
            'answer': 'PNG प्रारूप के मुख्य फायदे हैं: हानिरहित संपीड़न के साथ पूर्ण छवि गुणवत्ता, पारदर्शिता समर्थन, बेहतर रंग गहराई, वेब ब्राउज़र में पूर्ण संगतता।'
        },
        {
            'question': 'मैं कितने MB तक की फ़ाइल अपलोड कर सकता हूं?',
            'answer': 'हमारे JPG PNG कन्वर्टर के साथ, आप एक बार में 10 MB तक की फ़ाइलें अपलोड कर सकते हैं। यह आकार अधिकांश फोटो और छवि फ़ाइलों के लिए पर्याप्त है।'
        }
    ]
}

# Paths
DATA_FOLDER = 'data'
UPLOAD_FOLDER = 'uploads'
CONVERTED_FOLDER = 'converted'
CONFIG_FILE = os.path.join(DATA_FOLDER, 'config.json')
STATS_FILE = os.path.join(DATA_FOLDER, 'stats.json')
ERROR_LOG_FILE = os.path.join(DATA_FOLDER, 'error_log.json')
VISITOR_LOG_FILE = os.path.join(DATA_FOLDER, 'visitor_log.json')
USERS_FILE = os.path.join(DATA_FOLDER, 'users.json')
SETTINGS_FILE = os.path.join(DATA_FOLDER, 'settings.json')
LOGIN_ATTEMPTS_FILE = os.path.join(DATA_FOLDER, 'login_attempts.json')
ADMIN_LOGS_FILE = os.path.join(DATA_FOLDER, 'admin_logs.json')

# Create directories
for folder in [DATA_FOLDER, UPLOAD_FOLDER, CONVERTED_FOLDER]:
    os.makedirs(folder, exist_ok=True)

ALLOWED_EXTENSIONS_JPG_TO_PNG = {'jpg', 'jpeg'}
ALLOWED_EXTENSIONS_PNG_TO_JPG = {'png'}
ALLOWED_MIME_TYPES = {'image/jpeg', 'image/jpg', 'image/png'}

# Default configuration
DEFAULT_CONFIG = {
    "max_upload_size_mb": 10,
    "delete_after_hours": 48,
    "ads_code": "",
    "success_message": "🎉 Dosyanız başarıyla PNG formatına dönüştürüldü! Artık indirebilirsiniz."
}

# Default stats
DEFAULT_STATS = {
    "total_conversions": 0,
    "total_data_mb": 0,
    "conversions": [],
    "last_updated": datetime.now().isoformat()
}

# Default users with bcrypt hashed password
DEFAULT_USERS = {
    "users": [
        {
            "id": 1,
            "username": "Dijita",
            "password": bcrypt.hashpw("Dijita1234@@".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            "role": "admin",
            "created_at": datetime.now().isoformat(),
            "last_login": None
        }
    ]
}

# Default settings
DEFAULT_SETTINGS = {
    "theme": "dark",
    "ad_placement": "after_conversion",
    "custom_ad_code": "",
    "max_batch_files": 20,
    "seo_title": "JPG'den PNG'ye Dönüştürücü - Ücretsiz Online Araç",
    "seo_description": "JPG ve JPEG dosyalarınızı PNG formatına hızlı ve güvenli bir şekilde dönüştürün. Kalite kaybı olmadan, tamamen ücretsiz.",
    "google_analytics_id": "",
    "google_search_console_id": "",
    "enable_hreflang": True,
    "language_meta_descriptions": {
        "en": "Convert your JPG and JPEG files to PNG format quickly and securely. Completely free with no quality loss.",
        "tr": "JPG ve JPEG dosyalarınızı PNG formatına hızlı ve güvenli bir şekilde dönüştürün. Kalite kaybı olmadan, tamamen ücretsiz.",
        "es": "Convierte tus archivos JPG y JPEG a formato PNG de forma rápida y segura. Completamente gratis sin pérdida de calidad.",
        "de": "Konvertieren Sie Ihre JPG- und JPEG-Dateien schnell und sicher in das PNG-Format. Völlig kostenlos ohne Qualitätsverlust.",
        "fr": "Convertissez vos fichiers JPG et JPEG au format PNG rapidement et en toute sécurité. Entièrement gratuit sans perte de qualité.",
        "ar": "قم بتحويل ملفات JPG و JPEG إلى تنسيق PNG بسرعة وأمان. مجاني تماماً بدون فقدان الجودة.",
        "ru": "Конвертируйте ваши JPG и JPEG файлы в формат PNG быстро и безопасно. Совершенно бесплатно без потери качества.",
        "zh": "快速安全地将您的JPG和JPEG文件转换为PNG格式。完全免费，无质量损失。",
        "hi": "अपनी JPG और JPEG फाइलों को PNG फॉर्मेट में तेज़ी से और सुरक्षित रूप से कन्वर्ट करें। बिल्कुल मुफ्त, गुणवत्ता की हानि के बिना।"
    },
    "structured_data_software": "",
    "structured_data_faq": "",
    "preload_fonts": "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap",
    "preload_css": ""
}

# WTForms for secure form handling
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=100)])

class AdminConfigForm(FlaskForm):
    max_upload_size_mb = IntegerField('Max Upload Size (MB)', validators=[DataRequired(), NumberRange(min=1, max=100)])
    delete_after_hours = IntegerField('Delete After Hours', validators=[DataRequired(), NumberRange(min=1, max=720)])
    ads_code = TextAreaField('AdSense Code')
    success_message = TextAreaField('Success Message', validators=[DataRequired()])

class AdminSettingsForm(FlaskForm):
    theme = SelectField('Theme', choices=[('dark', 'Dark'), ('light', 'Light'), ('blue', 'Blue')])
    ad_placement = SelectField('Ad Placement', choices=[('top', 'Top'), ('after_conversion', 'After Conversion'), ('footer', 'Footer')])
    custom_ad_code = TextAreaField('Custom Ad Code')
    max_batch_files = IntegerField('Max Batch Files', validators=[DataRequired(), NumberRange(min=1, max=100)])
    seo_title = StringField('SEO Title', validators=[DataRequired(), Length(max=200)])
    seo_description = TextAreaField('SEO Description', validators=[DataRequired(), Length(max=500)])

class SEOSettingsForm(FlaskForm):
    google_analytics_id = StringField('Google Analytics ID')
    google_search_console_id = StringField('Google Search Console ID')
    enable_hreflang = SelectField('Enable Hreflang', choices=[('true', 'Yes'), ('false', 'No')])
    structured_data_software = TextAreaField('Software JSON-LD')
    structured_data_faq = TextAreaField('FAQ JSON-LD')
    preload_fonts = StringField('Preload Fonts URL')
    preload_css = StringField('Preload CSS URL')

class AddUserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=100)])
    role = SelectField('Role', choices=[('admin', 'Admin')])

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired(), Length(min=6, max=100)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired()])

def load_users():
    """Load users from JSON file"""
    try:
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_USERS.copy()

def save_users(users_data):
    """Save users to JSON file"""
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users_data, f, ensure_ascii=False, indent=2)

def load_login_attempts():
    """Load login attempts tracking"""
    try:
        with open(LOGIN_ATTEMPTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_login_attempts(attempts_data):
    """Save login attempts tracking"""
    with open(LOGIN_ATTEMPTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(attempts_data, f, ensure_ascii=False, indent=2)

def log_admin_activity(action, username, ip_address, success=True, details=None):
    """Log admin activities securely"""
    try:
        if os.path.exists(ADMIN_LOGS_FILE):
            with open(ADMIN_LOGS_FILE, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        else:
            logs = []

        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'username': username,
            'ip_address': ip_address,
            'success': success,
            'details': details
        }

        logs.append(log_entry)

        # Keep only last 1000 log entries
        if len(logs) > 1000:
            logs = logs[-1000:]

        with open(ADMIN_LOGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def is_ip_blocked(ip_address):
    """Check if IP is blocked due to too many failed attempts"""
    attempts = load_login_attempts()
    ip_data = attempts.get(ip_address, {})
    
    if ip_data:
        failed_count = ip_data.get('failed_count', 0)
        last_attempt = datetime.fromisoformat(ip_data.get('last_attempt', datetime.now().isoformat()))
        
        # Block for 10 minutes after 3 failed attempts
        if failed_count >= 3:
            if datetime.now() - last_attempt < timedelta(minutes=10):
                return True
            else:
                # Reset after block period
                attempts[ip_address] = {'failed_count': 0, 'last_attempt': datetime.now().isoformat()}
                save_login_attempts(attempts)
    
    return False

def record_login_attempt(ip_address, success):
    """Record login attempt for brute force protection"""
    attempts = load_login_attempts()
    
    if success:
        # Reset on successful login
        if ip_address in attempts:
            del attempts[ip_address]
    else:
        # Increment failed attempts
        ip_data = attempts.get(ip_address, {'failed_count': 0})
        ip_data['failed_count'] += 1
        ip_data['last_attempt'] = datetime.now().isoformat()
        attempts[ip_address] = ip_data
    
    save_login_attempts(attempts)

def check_user_credentials(username, password):
    """Check if username/password combination is valid with bcrypt"""
    users_data = load_users()
    for user in users_data['users']:
        if user['username'] == username:
            # Check if password is bcrypt hashed or plain text (for migration)
            if user['password'].startswith('$2b$'):
                # bcrypt hash
                if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                    # Update last login
                    user['last_login'] = datetime.now().isoformat()
                    save_users(users_data)
                    return user
            else:
                # Plain text password - upgrade to bcrypt
                if user['password'] == password:
                    user['password'] = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                    user['last_login'] = datetime.now().isoformat()
                    save_users(users_data)
                    return user
    return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        # Check session expiry (15 minutes)
        if 'last_activity' in session:
            last_activity = datetime.fromisoformat(session['last_activity'])
            if datetime.now() - last_activity > timedelta(minutes=15):
                session.clear()
                flash('Oturum süresi doldu. Lütfen tekrar giriş yapın.', 'error')
                return redirect(url_for('login'))
        
        # Update last activity
        session['last_activity'] = datetime.now().isoformat()
        return f(*args, **kwargs)
    return decorated_function

def load_settings():
    """Load admin settings from JSON file"""
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_SETTINGS.copy()

def save_settings(settings_data):
    """Save admin settings to JSON file"""
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(settings_data, f, ensure_ascii=False, indent=2)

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

def get_next_conversion_number():
    """Get the next conversion number for SEO-friendly filenames"""
    stats = load_stats()
    return stats.get('total_conversions', 0) + 1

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

def log_error(error_type, error_message, filename=None, ip_address=None):
    """Log errors to error_log.json"""
    try:
        if os.path.exists(ERROR_LOG_FILE):
            with open(ERROR_LOG_FILE, 'r', encoding='utf-8') as f:
                error_log = json.load(f)
        else:
            error_log = []

        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'error_type': error_type,
            'error_message': error_message,
            'filename': filename,
            'ip_address': ip_address
        }

        error_log.append(error_entry)

        # Keep only last 100 errors
        if len(error_log) > 100:
            error_log = error_log[-100:]

        with open(ERROR_LOG_FILE, 'w', encoding='utf-8') as f:
            json.dump(error_log, f, ensure_ascii=False, indent=2)
    except Exception:
        pass  # Don't let logging errors break the app

def get_country_from_ip(ip_address):
    """Get country from IP using free GeoIP service"""
    try:
        if ip_address in ['127.0.0.1', 'localhost', '::1']:
            return 'Local'

        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get('country', 'Unknown')
        return 'Unknown'
    except Exception:
        return 'Unknown'

def log_visitor(ip_address, country):
    """Log visitor info"""
    try:
        if os.path.exists(VISITOR_LOG_FILE):
            with open(VISITOR_LOG_FILE, 'r', encoding='utf-8') as f:
                visitor_log = json.load(f)
        else:
            visitor_log = []

        visitor_entry = {
            'timestamp': datetime.now().isoformat(),
            'ip_address': ip_address,
            'country': country
        }

        visitor_log.append(visitor_entry)

        # Keep only last 1000 visitors
        if len(visitor_log) > 1000:
            visitor_log = visitor_log[-1000:]

        with open(VISITOR_LOG_FILE, 'w', encoding='utf-8') as f:
            json.dump(visitor_log, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def get_folder_size(folder_path):
    """Get folder size in MB"""
    try:
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(folder_path):
            for filename in filenames:
                file_path = os.path.join(dirpath, filename)
                if os.path.exists(file_path):
                    total_size += os.path.getsize(file_path)
        return total_size / (1024 * 1024)  # Convert to MB
    except Exception:
        return 0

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

def get_daily_conversion_stats():
    """Get daily conversion statistics for chart"""
    try:
        stats = load_stats()
        daily_counts = {}

        for conversion in stats['conversions']:
            date = conversion['timestamp'][:10]  # Get YYYY-MM-DD
            daily_counts[date] = daily_counts.get(date, 0) + 1

        # Get last 7 days
        from datetime import date, timedelta
        today = date.today()
        last_7_days = []

        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            day_str = day.isoformat()
            last_7_days.append({
                'date': day_str,
                'count': daily_counts.get(day_str, 0)
            })

        return last_7_days
    except Exception:
        return []

def get_country_stats():
    """Get conversion statistics by country"""
    try:
        if not os.path.exists(VISITOR_LOG_FILE):
            return []

        with open(VISITOR_LOG_FILE, 'r', encoding='utf-8') as f:
            visitor_log = json.load(f)

        country_counts = {}
        for visitor in visitor_log:
            country = visitor.get('country', 'Unknown')
            country_counts[country] = country_counts.get(country, 0) + 1

        # Sort by count and return top 10
        sorted_countries = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        return [{'country': country, 'count': count} for country, count in sorted_countries]
    except Exception:
        return []

def detect_language():
    """Detect user language from browser or session"""
    if 'language' in session:
        return session['language']
    
    # Get browser language
    accept_language = request.headers.get('Accept-Language', 'en')
    if 'tr' in accept_language.lower():
        return 'tr'
    elif 'es' in accept_language.lower():
        return 'es'
    elif 'de' in accept_language.lower():
        return 'de'
    elif 'fr' in accept_language.lower():
        return 'fr'
    elif 'ar' in accept_language.lower():
        return 'ar'
    elif 'ru' in accept_language.lower():
        return 'ru'
    elif 'zh' in accept_language.lower():
        return 'zh'
    elif 'hi' in accept_language.lower():
        return 'hi'
    return 'en'

def get_text(key, lang=None):
    """Get localized text"""
    if lang is None:
        lang = detect_language()
    return LANGUAGES.get(lang, LANGUAGES['en']).get(key, key)

def get_meta_description(lang=None, conversion_type='jpg_to_png'):
    """Get dynamic meta description based on language and conversion type"""
    if lang is None:
        lang = detect_language()
    
    if conversion_type == 'png_to_jpg':
        if lang == 'en':
            return 'Convert your PNG files to JPG format quickly and securely. Completely free with optimized quality.'
        else:
            return 'PNG dosyalarınızı JPG formatına hızlı ve güvenli bir şekilde dönüştürün. Optimize edilmiş kalite ile tamamen ücretsiz.'
    else:  # jpg_to_png
        return LANGUAGES.get(lang, LANGUAGES['en']).get('description', 'JPG ve JPEG dosyalarınızı PNG formatına hızlı ve güvenli bir şekilde dönüştürün.')

def cleanup_old_files():
    """Clean up old converted files based on config"""
    config = load_config()
    delete_after_hours = config.get('delete_after_hours', 48)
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

def sanitize_input(text):
    """Sanitize user input to prevent XSS"""
    if not text:
        return text
    # Basic XSS prevention - escape HTML characters
    import html
    return html.escape(str(text).strip())

def sanitize_turkish_filename(filename):
    """Replace Turkish characters with safe alternatives"""
    turkish_chars = {
        'ğ': 'g', 'Ğ': 'G',
        'ü': 'u', 'Ü': 'U',
        'ş': 's', 'Ş': 'S',
        'ç': 'c', 'Ç': 'C',
        'ö': 'o', 'Ö': 'O',
        'ı': 'i', 'İ': 'I'
    }

    for turkish, safe in turkish_chars.items():
        filename = filename.replace(turkish, safe)

    # Remove any remaining non-ASCII characters and special chars
    filename = re.sub(r'[^\w\-_\.]', '_', filename)
    return filename

def allowed_file(filename, conversion_type='jpg_to_png'):
    if conversion_type == 'jpg_to_png':
        allowed_exts = ALLOWED_EXTENSIONS_JPG_TO_PNG
    else:  # png_to_jpg
        allowed_exts = ALLOWED_EXTENSIONS_PNG_TO_JPG
    
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_exts

def validate_file_security(file_stream, filename):
    """Enhanced file validation with MIME type checking"""
    # Check file extension
    if not filename or '.' not in filename:
        return False, "Invalid filename"
    
    ext = filename.rsplit('.', 1)[1].lower()
    if ext not in (ALLOWED_EXTENSIONS_JPG_TO_PNG | ALLOWED_EXTENSIONS_PNG_TO_JPG):
        return False, "File extension not allowed"
    
    # Check MIME type using python-magic
    try:
        file_stream.seek(0)
        file_data = file_stream.read(2048)  # Read first 2KB for MIME detection
        file_stream.seek(0)
        
        mime_type = magic.from_buffer(file_data, mime=True)
        if mime_type not in ALLOWED_MIME_TYPES:
            return False, f"MIME type {mime_type} not allowed"
        
        # Additional check: try to open as image
        try:
            img = Image.open(file_stream)
            img.verify()  # Verify it's a valid image
            file_stream.seek(0)  # Reset stream position
        except Exception:
            return False, "File is not a valid image"
        
        return True, "Valid file"
    except Exception as e:
        return False, f"File validation error: {str(e)}"

def check_file_size(file_stream):
    """Check if file size is within limits"""
    config = load_config()
    max_size_mb = config.get('max_upload_size_mb', 10)
    max_size_bytes = max_size_mb * 1024 * 1024

    file_stream.seek(0, 2)  # Seek to end
    file_size = file_stream.tell()
    file_stream.seek(0)  # Reset to beginning

    return file_size <= max_size_bytes, file_size, max_size_mb

@app.before_request
def before_request():
    """Clean up old files and set security headers"""
    cleanup_old_files()
    
    # Set security headers
    @app.after_request
    def after_request(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        
        # Set secure cookie flags for admin sessions
        if 'user_id' in session:
            response.set_cookie('session', httponly=True, secure=True, samesite='Lax')
        
        return response

@app.route('/api/translations')
def get_translations():
    """API endpoint to get all translations for client-side use"""
    return jsonify({
        'languages': LANGUAGES,
        'language_names': LANGUAGE_NAMES
    })

@app.route('/login', methods=['GET', 'POST'])
def login():
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    # Check if IP is blocked
    if is_ip_blocked(ip_address):
        flash('Çok fazla başarısız giriş denemesi. 10 dakika sonra tekrar deneyin.', 'error')
        log_admin_activity('login_blocked', '', ip_address, False, 'IP blocked due to brute force')
        return render_template('login.html', settings=load_settings())

    form = LoginForm()
    
    if form.validate_on_submit():
        username = sanitize_input(form.username.data)
        password = form.password.data
        
        user = check_user_credentials(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['last_activity'] = datetime.now().isoformat()
            
            # Set secure session cookies
            session.permanent = True
            app.permanent_session_lifetime = timedelta(minutes=15)
            
            record_login_attempt(ip_address, True)
            log_admin_activity('login_success', username, ip_address, True)
            flash('Başarıyla giriş yaptınız!', 'success')
            return redirect(url_for('admin_panel'))
        else:
            record_login_attempt(ip_address, False)
            log_admin_activity('login_failed', username, ip_address, False, 'Invalid credentials')
            flash('Kullanıcı adı veya şifre hatalı!', 'error')

    return render_template('login.html', settings=load_settings(), form=form)

@app.route('/logout')
def logout():
    username = session.get('username', 'Unknown')
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    log_admin_activity('logout', username, ip_address, True)
    session.clear()
    flash('Başarıyla çıkış yaptınız!', 'success')
    return redirect(url_for('login'))

@app.route('/')
def index():
    config = load_config()
    settings = load_settings()
    
    # Handle language selection
    lang = request.args.get('lang', detect_language())
    if lang in LANGUAGES:
        session['language'] = lang
    else:
        lang = 'en'

    # Log visitor
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    country = get_country_from_ip(ip_address)
    log_visitor(ip_address, country)

    # Generate hreflang tags
    hreflang_tags = []
    if settings.get('enable_hreflang', True):
        base_url = request.url_root.rstrip('/')
        for lang_code in LANGUAGES.keys():
            hreflang_tags.append({
                'lang': lang_code,
                'url': f"{base_url}/?lang={lang_code}"
            })

    # Get language-specific meta description
    meta_desc = settings.get('language_meta_descriptions', {}).get(lang) or get_meta_description(lang, 'jpg_to_png')
    
    # Parse structured data from settings
    structured_data_software = ""
    structured_data_faq = ""
    
    if settings.get('structured_data_software'):
        try:
            structured_data_software = json.loads(settings['structured_data_software'])
        except:
            structured_data_software = ""
    
    if settings.get('structured_data_faq'):
        try:
            structured_data_faq = json.loads(settings['structured_data_faq'])
        except:
            structured_data_faq = ""

    return render_template('index.html', 
                         config=config, 
                         settings=settings,
                         lang=lang,
                         texts=LANGUAGES[lang],
                         faq_data=FAQ_DATA.get(lang, FAQ_DATA['en']),
                         language_names=LANGUAGE_NAMES,
                         all_languages=LANGUAGES,
                         meta_description=meta_desc,
                         hreflang_tags=hreflang_tags,
                         structured_data_software=structured_data_software,
                         structured_data_faq=structured_data_faq)

@app.route('/upload', methods=['POST'])
@csrf.exempt  # This is for public file upload - we'll validate manually
def upload_file():
    config = load_config()
    settings = load_settings()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()

    try:
        # Check if it's batch upload
        batch_mode = request.form.get('batch_mode') == 'true'
        
        if batch_mode:
            return handle_batch_upload(config, settings, ip_address)
        else:
            return handle_single_upload(config, settings, ip_address)

    except Exception as e:
        error_msg = f'Dönüştürme sırasında hata oluştu: {str(e)}'
        log_error('conversion_error', str(e), None, ip_address)
        flash(error_msg, 'error')
        return redirect(url_for('index'))

def handle_single_upload(config, settings, ip_address):
    try:
        if 'file' not in request.files:
            log_error('upload_error', 'No file in request', None, ip_address)
            flash('Lütfen bir dosya seçin', 'error')
            return redirect(url_for('index'))

        file = request.files['file']

        if file.filename == '':
            log_error('upload_error', 'Empty filename', None, ip_address)
            flash('Dosya seçilmedi', 'error')
            return redirect(url_for('index'))

        # Sanitize Turkish characters in filename
        sanitized_filename = sanitize_turkish_filename(file.filename)

        # Enhanced security validation
        is_valid, validation_message = validate_file_security(file.stream, sanitized_filename)
        if not is_valid:
            log_error('upload_error', f'File validation failed: {validation_message}', sanitized_filename, ip_address)
            flash(f'Dosya doğrulama hatası: {validation_message}', 'error')
            return redirect(url_for('index'))

        if not allowed_file(sanitized_filename, 'jpg_to_png'):
            log_error('upload_error', 'Invalid file type', sanitized_filename, ip_address)
            flash('Sadece JPG ve JPEG dosyaları kabul edilmektedir', 'error')
            return redirect(url_for('index'))

        # Check file size
        size_ok, file_size, max_size = check_file_size(file.stream)
        if not size_ok:
            log_error('upload_error', f'File too large: {file_size} bytes', sanitized_filename, ip_address)
            flash(f'Dosya boyutu çok büyük. Maksimum {max_size} MB yükleyebilirsiniz.', 'error')
            return redirect(url_for('index'))

        # Open and convert the image
        img = Image.open(file.stream)

        # Convert to RGB if necessary
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')

        # Generate SEO-friendly output filename
        original_name = secure_filename(sanitized_filename)
        conversion_number = get_next_conversion_number()
        output_filename = f"converted-{conversion_number}.png"
        output_path = os.path.join(CONVERTED_FOLDER, output_filename)

        # Save as PNG
        img.save(output_path, 'PNG', optimize=True)

        # Calculate file size in MB
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)

        # Update statistics
        update_stats(original_name, output_filename, file_size_mb)

        lang = session.get('language', 'en')
        success_message = config.get('success_message', DEFAULT_CONFIG['success_message'])
        flash(success_message, 'success')

        return render_template('index.html', 
                             converted_file=output_filename,
                             original_filename=original_name,
                             config=config,
                             settings=settings,
                             lang=lang,
                             texts=LANGUAGES[lang],
                             language_names=LANGUAGE_NAMES,
                             all_languages=LANGUAGES,
                             faq_data=FAQ_DATA)

    except Exception as e:
        error_msg = f'Dönüştürme sırasında hata oluştu: {str(e)}'
        log_error('conversion_error', str(e), file.filename if 'file' in locals() else None, ip_address)
        flash(error_msg, 'error')
        return redirect(url_for('index'))

def handle_batch_upload(config, settings, ip_address):
    try:
        files = request.files.getlist('files')
        max_batch_files = settings.get('max_batch_files', 20)
        
        if not files or len(files) == 0:
            flash('Lütfen en az bir dosya seçin', 'error')
            return redirect(url_for('index'))
            
        if len(files) > max_batch_files:
            flash(f'Maksimum {max_batch_files} dosya yükleyebilirsiniz', 'error')
            return redirect(url_for('index'))

        converted_files = []
        total_size_mb = 0
        
        # Create a unique batch folder
        batch_id = int(time.time())
        batch_folder = os.path.join(CONVERTED_FOLDER, f'batch_{batch_id}')
        os.makedirs(batch_folder, exist_ok=True)
        
        for file in files:
            if file.filename == '':
                continue
                
            # Sanitize Turkish characters in filename
            sanitized_filename = sanitize_turkish_filename(file.filename)
            
            # Enhanced security validation
            is_valid, validation_message = validate_file_security(file.stream, sanitized_filename)
            if not is_valid:
                flash(f'{sanitized_filename}: {validation_message}', 'error')
                continue
            
            if not allowed_file(sanitized_filename, 'jpg_to_png'):
                flash(f'{sanitized_filename}: Sadece JPG ve JPEG dosyaları kabul edilmektedir', 'error')
                continue
                
            # Check file size
            size_ok, file_size, max_size = check_file_size(file.stream)
            if not size_ok:
                flash(f'{sanitized_filename}: Dosya boyutu çok büyük (Max: {max_size} MB)', 'error')
                continue
                
            try:
                # Open and convert the image
                img = Image.open(file.stream)
                
                # Convert to RGB if necessary
                if img.mode not in ('RGB', 'RGBA'):
                    img = img.convert('RGB')
                
                # Generate SEO-friendly output filename
                original_name = secure_filename(sanitized_filename)
                conversion_number = get_next_conversion_number()
                output_filename = f"converted-{conversion_number}.png"
                output_path = os.path.join(batch_folder, output_filename)
                
                # Save as PNG
                img.save(output_path, 'PNG', optimize=True)
                
                # Calculate file size in MB
                file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
                total_size_mb += file_size_mb
                
                converted_files.append({
                    'original': original_name,
                    'converted': output_filename,
                    'size_mb': file_size_mb
                })
                
                # Update statistics for each file
                update_stats(original_name, output_filename, file_size_mb)
                
            except Exception as e:
                flash(f'{sanitized_filename}: Dönüştürme hatası - {str(e)}', 'error')
                continue
        
        if not converted_files:
            flash('Hiçbir dosya dönüştürülemedi', 'error')
            # Clean up empty batch folder
            if os.path.exists(batch_folder):
                shutil.rmtree(batch_folder)
            return redirect(url_for('index'))
        
        # Create ZIP file
        zip_filename = f'converted_images_{batch_id}.zip'
        zip_path = os.path.join(CONVERTED_FOLDER, zip_filename)
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for converted_file in converted_files:
                file_path = os.path.join(batch_folder, converted_file['converted'])
                zipf.write(file_path, converted_file['converted'])
        
        # Clean up individual files
        shutil.rmtree(batch_folder)
        
        lang = session.get('language', 'en')
        success_message = f'🎉 {len(converted_files)} dosya başarıyla PNG formatına dönüştürüldü! ZIP dosyasını indirebilirsiniz.'
        flash(success_message, 'success')
        
        return render_template('index.html', 
                             converted_zip=zip_filename,
                             batch_info={
                                 'file_count': len(converted_files),
                                 'total_size_mb': round(total_size_mb, 2),
                                 'files': converted_files
                             },
                             config=config,
                             settings=settings,
                             lang=lang,
                             texts=LANGUAGES[lang],
                             language_names=LANGUAGE_NAMES,
                             all_languages=LANGUAGES,
                             faq_data=FAQ_DATA)
                             
    except Exception as e:
        error_msg = f'Toplu dönüştürme sırasında hata oluştu: {str(e)}'
        log_error('batch_conversion_error', str(e), None, ip_address)
        flash(error_msg, 'error')
        return redirect(url_for('index'))

@app.route('/png-to-jpg')
def png_to_jpg_page():
    config = load_config()
    settings = load_settings()
    
    # Handle language selection
    lang = request.args.get('lang', detect_language())
    if lang in LANGUAGES:
        session['language'] = lang
    else:
        lang = 'en'

    # Log visitor
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    country = get_country_from_ip(ip_address)
    log_visitor(ip_address, country)

    # Create PNG to JPG specific texts
    png_to_jpg_texts = LANGUAGES[lang].copy()
    if lang == 'tr':
        png_to_jpg_texts.update({
            'title': 'PNG\'den JPG\'ye Dönüştürücü - Ücretsiz Online Araç',
            'main_heading': 'PNG\'den JPG\'ye Dönüştürücü',
            'subtitle': 'PNG dosylarınızı JPG formatına dönüştürün',
            'supported_formats': 'Desteklenen format: PNG',
            'download_button': 'JPG Dosyasını İndir'
        })
    else:
        png_to_jpg_texts.update({
            'title': 'PNG to JPG Converter - Free Online Tool',
            'main_heading': 'PNG to JPG Converter',
            'subtitle': 'Convert your PNG files to JPG format',
            'supported_formats': 'Supported format: PNG',
            'download_button': 'Download JPG File'
        })

    return render_template('png_to_jpg.html', 
                         config=config, 
                         settings=settings,
                         lang=lang,
                         texts=png_to_jpg_texts,
                         language_names=LANGUAGE_NAMES,
                         all_languages=LANGUAGES,
                         meta_description=get_meta_description(lang, 'png_to_jpg'))

@app.route('/upload-png-to-jpg', methods=['POST'])
@csrf.exempt  # This is for public file upload - we'll validate manually
def upload_png_to_jpg():
    config = load_config()
    settings = load_settings()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()

    try:
        if 'file' not in request.files:
            log_error('upload_error', 'No file in request', None, ip_address)
            flash('Lütfen bir PNG dosyası seçin', 'error')
            return redirect(url_for('png_to_jpg_page'))

        file = request.files['file']

        if file.filename == '':
            log_error('upload_error', 'Empty filename', None, ip_address)
            flash('Dosya seçilmedi', 'error')
            return redirect(url_for('png_to_jpg_page'))

        # Sanitize Turkish characters in filename
        sanitized_filename = sanitize_turkish_filename(file.filename)

        # Enhanced security validation
        is_valid, validation_message = validate_file_security(file.stream, sanitized_filename)
        if not is_valid:
            log_error('upload_error', f'File validation failed: {validation_message}', sanitized_filename, ip_address)
            flash(f'Dosya doğrulama hatası: {validation_message}', 'error')
            return redirect(url_for('png_to_jpg_page'))

        if not allowed_file(sanitized_filename, 'png_to_jpg'):
            log_error('upload_error', 'Invalid file type', sanitized_filename, ip_address)
            flash('Sadece PNG dosyaları kabul edilmektedir', 'error')
            return redirect(url_for('png_to_jpg_page'))

        # Check file size
        size_ok, file_size, max_size = check_file_size(file.stream)
        if not size_ok:
            log_error('upload_error', f'File too large: {file_size} bytes', sanitized_filename, ip_address)
            flash(f'Dosya boyutu çok büyük. Maksimum {max_size} MB yükleyebilirsiniz.', 'error')
            return redirect(url_for('png_to_jpg_page'))

        # Open and convert the image
        img = Image.open(file.stream)

        # Convert RGBA to RGB if necessary
        if img.mode == 'RGBA':
            # Create a white background
            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
            rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = rgb_img
        elif img.mode not in ('RGB',):
            img = img.convert('RGB')

        # Generate SEO-friendly output filename
        original_name = secure_filename(sanitized_filename)
        conversion_number = get_next_conversion_number()
        output_filename = f"converted-{conversion_number}.jpg"
        output_path = os.path.join(CONVERTED_FOLDER, output_filename)

        # Save as JPG with quality optimization
        img.save(output_path, 'JPEG', quality=85, optimize=True)

        # Calculate file size in MB
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)

        # Update statistics
        update_stats(original_name, output_filename, file_size_mb)

        lang = session.get('language', 'en')
        success_message = '🎉 Dosyanız başarıyla JPG formatına dönüştürüldü! Artık indirebilirsiniz.'
        flash(success_message, 'success')

        # Create PNG to JPG specific texts for response
        png_to_jpg_texts = LANGUAGES[lang].copy()
        if lang == 'tr':
            png_to_jpg_texts.update({
                'title': 'PNG\'den JPG\'ye Dönüştürücü - Ücretsiz Online Araç',
                'main_heading': 'PNG\'den JPG\'ye Dönüştürücü',
                'subtitle': 'PNG dosylarınızı JPG formatına dönüştürün',
                'supported_formats': 'Desteklenen format: PNG',
                'download_button': 'JPG Dosyasını İndir'
            })
        else:
            png_to_jpg_texts.update({
                'title': 'PNG to JPG Converter - Free Online Tool',
                'main_heading': 'PNG to JPG Converter',
                'subtitle': 'Convert your PNG files to JPG format',
                'supported_formats': 'Supported format: PNG',
                'download_button': 'Download JPG File'
            })

        return render_template('png_to_jpg.html', 
                             converted_file=output_filename,
                             original_filename=original_name,
                             config=config,
                             settings=settings,
                             lang=lang,
                             texts=png_to_jpg_texts,
                             language_names=LANGUAGE_NAMES,
                             all_languages=LANGUAGES,
                             meta_description=get_meta_description(lang, 'png_to_jpg'))

    except Exception as e:
        error_msg = f'Dönüştürme sırasında hata oluştu: {str(e)}'
        log_error('conversion_error', str(e), file.filename if 'file' in locals() else None, ip_address)
        flash(error_msg, 'error')
        return redirect(url_for('png_to_jpg_page'))

@app.route('/sitemap.xml')
def sitemap():
    """Generate dynamic sitemap.xml"""
    # Get the base URL
    base_url = request.url_root
    
    # Define all routes with their priorities and change frequencies
    routes = [
        {'url': '', 'priority': '1.0', 'changefreq': 'daily'},  # Homepage
        {'url': 'png-to-jpg', 'priority': '0.8', 'changefreq': 'weekly'},  # PNG to JPG
    ]
    
    # Add language variants
    languages = list(LANGUAGES.keys())
    
    sitemap_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">'''
    
    for route in routes:
        for lang in languages:
            if route['url']:
                url = urljoin(base_url, f"{route['url']}?lang={lang}")
            else:
                url = f"{base_url}?lang={lang}"
            
            sitemap_xml += f'''
    <url>
        <loc>{url}</loc>
        <lastmod>{datetime.now().strftime('%Y-%m-%d')}</lastmod>
        <changefreq>{route['changefreq']}</changefreq>
        <priority>{route['priority']}</priority>
    </url>'''
    
    sitemap_xml += '''
</urlset>'''
    
    return Response(sitemap_xml, mimetype='application/xml')

@app.route('/robots.txt')
def robots():
    """Generate dynamic robots.txt"""
    base_url = request.url_root
    sitemap_url = urljoin(base_url, 'sitemap.xml')
    
    robots_txt = f'''User-agent: *
Allow: /
Allow: /png-to-jpg
Disallow: /admin-7852
Disallow: /login
Disallow: /logout
Disallow: /download/
Disallow: /uploads/
Disallow: /converted/

Sitemap: {sitemap_url}'''
    
    return Response(robots_txt, mimetype='text/plain')

@app.route('/feedback', methods=['POST'])
@csrf.exempt  # This is for public feedback - we'll validate manually
def submit_feedback():
    """Handle feedback form submissions"""
    try:
        name = sanitize_input(request.form.get('name', '').strip())
        email = sanitize_input(request.form.get('email', '').strip())
        message = sanitize_input(request.form.get('message', '').strip())
        language = sanitize_input(request.form.get('language', 'en'))
        
        if not name or not email or not message:
            flash('Tüm alanları doldurun' if language == 'tr' else 'Please fill all fields', 'error')
            return redirect(url_for('index', lang=language))
        
        # Save feedback to file
        feedback_file = os.path.join(DATA_FOLDER, 'feedback.json')
        feedback_data = []
        
        if os.path.exists(feedback_file):
            with open(feedback_file, 'r', encoding='utf-8') as f:
                feedback_data = json.load(f)
        
        feedback_entry = {
            'timestamp': datetime.now().isoformat(),
            'name': name,
            'email': email,
            'message': message,
            'language': language,
            'ip_address': request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
        }
        
        feedback_data.append(feedback_entry)
        
        # Keep only last 100 feedback entries
        if len(feedback_data) > 100:
            feedback_data = feedback_data[-100:]
        
        with open(feedback_file, 'w', encoding='utf-8') as f:
            json.dump(feedback_data, f, ensure_ascii=False, indent=2)
        
        success_message = 'Geri bildiriminiz başarıyla gönderildi!' if language == 'tr' else 'Your feedback has been sent successfully!'
        flash(success_message, 'success')
        
    except Exception as e:
        error_message = 'Geri bildirim gönderilirken hata oluştu' if language == 'tr' else 'Error sending feedback'
        flash(error_message, 'error')
    
    return redirect(url_for('index', lang=language))

@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = os.path.join(CONVERTED_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            flash('Dosya bulunamadı veya süresi dolmuş', 'error')
            return redirect(url_for('index'))
    except Exception as e:
        flash(f'İndirme hatası: {str(e)}', 'error')
        return redirect(url_for('index'))

# SECURE ADMIN ROUTES WITH CUSTOM URL
@app.route('/admin-7852')
@login_required
def admin_panel():
    config = load_config()
    stats = get_stats_summary()
    settings = load_settings()
    users_data = load_users()

    # Log admin panel access
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    log_admin_activity('admin_panel_access', session.get('username'), ip_address, True)

    # Get error logs
    error_logs = []
    if os.path.exists(ERROR_LOG_FILE):
        with open(ERROR_LOG_FILE, 'r', encoding='utf-8') as f:
            error_logs = json.load(f)[-10:]  # Last 10 errors

    # Get feedback data
    feedback_data = []
    feedback_file = os.path.join(DATA_FOLDER, 'feedback.json')
    if os.path.exists(feedback_file):
        with open(feedback_file, 'r', encoding='utf-8') as f:
            feedback_data = json.load(f)[-20:]  # Last 20 feedback entries

    # Get disk usage
    uploads_size_mb = get_folder_size(UPLOAD_FOLDER)
    converted_size_mb = get_folder_size(CONVERTED_FOLDER)
    total_disk_usage = uploads_size_mb + converted_size_mb

    # Get daily conversion data for chart
    daily_stats = get_daily_conversion_stats()

    # Get country statistics
    country_stats = get_country_stats()

    return render_template('admin.html', 
                         config=config, 
                         stats=stats,
                         settings=settings,
                         users=users_data['users'],
                         current_user=session.get('username'),
                         error_logs=error_logs,
                         feedback_data=feedback_data,
                         uploads_size_mb=round(uploads_size_mb, 2),
                         converted_size_mb=round(converted_size_mb, 2),
                         total_disk_usage=round(total_disk_usage, 2),
                         daily_stats=daily_stats,
                         country_stats=country_stats,
                         languages=LANGUAGES,
                         language_names=LANGUAGE_NAMES)

@app.route('/admin-7852/kaydet', methods=['POST'])
@login_required
def save_admin_config():
    form = AdminConfigForm()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    try:
        if form.validate_on_submit():
            config = {
                'max_upload_size_mb': float(form.max_upload_size_mb.data),
                'delete_after_hours': int(form.delete_after_hours.data),
                'ads_code': sanitize_input(form.ads_code.data) if form.ads_code.data else '',
                'success_message': sanitize_input(form.success_message.data)
            }

            save_config(config)
            log_admin_activity('config_updated', session.get('username'), ip_address, True)
            flash('Ayarlar başarıyla kaydedildi!', 'success')
        else:
            flash('Form doğrulama hatası!', 'error')
    except Exception as e:
        log_admin_activity('config_update_failed', session.get('username'), ip_address, False, str(e))
        flash(f'Ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin-7852/ayarlar-kaydet', methods=['POST'])
@login_required
def save_admin_settings():
    form = AdminSettingsForm()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    try:
        if form.validate_on_submit():
            settings = load_settings()
            
            # Basic settings with input sanitization
            settings.update({
                'theme': sanitize_input(form.theme.data),
                'ad_placement': sanitize_input(form.ad_placement.data),
                'custom_ad_code': sanitize_input(form.custom_ad_code.data) if form.custom_ad_code.data else '',
                'max_batch_files': int(form.max_batch_files.data),
                'seo_title': sanitize_input(form.seo_title.data),
                'seo_description': sanitize_input(form.seo_description.data)
            })

            save_settings(settings)
            log_admin_activity('settings_updated', session.get('username'), ip_address, True)
            flash('Ayarlar başarıyla kaydedildi!', 'success')
        else:
            flash('Form doğrulama hatası!', 'error')
    except Exception as e:
        log_admin_activity('settings_update_failed', session.get('username'), ip_address, False, str(e))
        flash(f'Ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin-7852/seo-kaydet', methods=['POST'])
@login_required
def save_seo_settings():
    form = SEOSettingsForm()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    try:
        if form.validate_on_submit():
            settings = load_settings()
            
            # SEO settings with input sanitization
            settings.update({
                'google_analytics_id': sanitize_input(form.google_analytics_id.data) if form.google_analytics_id.data else '',
                'google_search_console_id': sanitize_input(form.google_search_console_id.data) if form.google_search_console_id.data else '',
                'enable_hreflang': form.enable_hreflang.data == 'true',
                'structured_data_software': sanitize_input(form.structured_data_software.data) if form.structured_data_software.data else '',
                'structured_data_faq': sanitize_input(form.structured_data_faq.data) if form.structured_data_faq.data else '',
                'preload_fonts': sanitize_input(form.preload_fonts.data) if form.preload_fonts.data else '',
                'preload_css': sanitize_input(form.preload_css.data) if form.preload_css.data else ''
            })

            # Language-specific meta descriptions with sanitization
            language_meta_descriptions = {}
            for lang in LANGUAGES.keys():
                desc_key = f'meta_description_{lang}'
                if request.form.get(desc_key):
                    language_meta_descriptions[lang] = sanitize_input(request.form.get(desc_key))
            
            if language_meta_descriptions:
                settings['language_meta_descriptions'] = language_meta_descriptions

            save_settings(settings)
            log_admin_activity('seo_settings_updated', session.get('username'), ip_address, True)
            flash('SEO ayarları başarıyla kaydedildi!', 'success')
        else:
            flash('Form doğrulama hatası!', 'error')
    except Exception as e:
        log_admin_activity('seo_settings_update_failed', session.get('username'), ip_address, False, str(e))
        flash(f'SEO ayarları kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin-7852/kullanici-ekle', methods=['POST'])
@login_required
def add_user():
    form = AddUserForm()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    try:
        if form.validate_on_submit():
            users_data = load_users()
            username = sanitize_input(form.username.data)
            password = form.password.data  # Don't sanitize password

            # Check if username already exists
            if any(u['username'] == username for u in users_data['users']):
                flash('Bu kullanıcı adı zaten mevcut!', 'error')
            else:
                new_user = {
                    'id': max([u['id'] for u in users_data['users']], default=0) + 1,
                    'username': username,
                    'password': bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
                    'role': form.role.data,
                    'created_at': datetime.now().isoformat(),
                    'last_login': None
                }

                users_data['users'].append(new_user)
                save_users(users_data)
                log_admin_activity('user_added', session.get('username'), ip_address, True, f'Added user: {username}')
                flash('Kullanıcı başarıyla eklendi!', 'success')
        else:
            flash('Form doğrulama hatası!', 'error')
    except Exception as e:
        log_admin_activity('user_add_failed', session.get('username'), ip_address, False, str(e))
        flash(f'Kullanıcı eklenirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin-7852/kullanici-sil/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    try:
        users_data = load_users()

        # Don't allow deleting the current user
        if user_id == session.get('user_id'):
            flash('Kendi hesabınızı silemezsiniz!', 'error')
        else:
            deleted_user = None
            for user in users_data['users']:
                if user['id'] == user_id:
                    deleted_user = user['username']
                    break
            
            users_data['users'] = [u for u in users_data['users'] if u['id'] != user_id]
            save_users(users_data)
            log_admin_activity('user_deleted', session.get('username'), ip_address, True, f'Deleted user: {deleted_user}')
            flash('Kullanıcı başarıyla silindi!', 'success')
    except Exception as e:
        log_admin_activity('user_delete_failed', session.get('username'), ip_address, False, str(e))
        flash(f'Kullanıcı silinirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin-7852/sifre-degistir', methods=['POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    try:
        if form.validate_on_submit():
            current_password = form.current_password.data
            new_password = form.new_password.data
            confirm_password = form.confirm_password.data

            if new_password != confirm_password:
                flash('Yeni şifreler eşleşmiyor!', 'error')
            else:
                users_data = load_users()
                for user in users_data['users']:
                    if user['id'] == session.get('user_id'):
                        # Check current password with bcrypt
                        if bcrypt.checkpw(current_password.encode('utf-8'), user['password'].encode('utf-8')):
                            user['password'] = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                            save_users(users_data)
                            log_admin_activity('password_changed', session.get('username'), ip_address, True)
                            flash('Şifreniz başarıyla değiştirildi!', 'success')
                        else:
                            log_admin_activity('password_change_failed', session.get('username'), ip_address, False, 'Invalid current password')
                            flash('Mevcut şifre hatalı!', 'error')
                        break
        else:
            flash('Form doğrulama hatası!', 'error')
    except Exception as e:
        log_admin_activity('password_change_error', session.get('username'), ip_address, False, str(e))
        flash(f'Şifre değiştirilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin-7852/istatistik-csv')
@login_required
def download_stats_csv():
    stats = load_stats()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    log_admin_activity('stats_csv_download', session.get('username'), ip_address, True)

    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(['Tarih', 'Saat', 'Orijinal Dosya', 'PNG Dosya', 'Boyut (MB)'])

    # Write data
    for conversion in stats['conversions']:
        timestamp = datetime.fromisoformat(conversion['timestamp'])
        writer.writerow([
            timestamp.strftime('%d.%m.%Y'),
            timestamp.strftime('%H:%M:%S'),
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

@app.route('/admin-7852/istatistik-temizle', methods=['POST'])
@login_required
def clear_stats():
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()
    
    try:
        save_stats(DEFAULT_STATS.copy())
        log_admin_activity('stats_cleared', session.get('username'), ip_address, True)
        flash('İstatistikler başarıyla temizlendi!', 'success')
    except Exception as e:
        log_admin_activity('stats_clear_failed', session.get('username'), ip_address, False, str(e))
        flash(f'İstatistikler temizlenirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    lang = session.get('language', 'en')
    settings = load_settings()
    return render_template('404.html', lang=lang, settings=settings), 404

@app.errorhandler(500)
def internal_error(error):
    lang = session.get('language', 'en')
    settings = load_settings()
    return render_template('500.html', lang=lang, settings=settings), 500

if __name__ == '__main__':
    # Initialize config and stats files if they don't exist
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
    if not os.path.exists(STATS_FILE):
        save_stats(DEFAULT_STATS)
    if not os.path.exists(USERS_FILE):
        save_users(DEFAULT_USERS)
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)

    # Try different ports if 5000 is in use
    ports_to_try = [5000, 8080, 8000, 3000, 5001]
    for port in ports_to_try:
        try:
            app.run(host='0.0.0.0', port=port, debug=False)
            break
        except OSError as e:
            if "Address already in use" in str(e) and port != ports_to_try[-1]:
                print(f"Port {port} is in use, trying next port...")
                continue
            else:
                raise e
