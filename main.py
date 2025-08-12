from flask import Flask, request, render_template, send_file, flash, redirect, url_for, Response, jsonify, session
from PIL import Image
import os
import io
import json
import csv
import re
import requests
import shutil
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
import base64
import time
import hashlib
import zipfile
from urllib.parse import urljoin
import uuid

# Extended Multilingual content with 9 languages - SEO Optimized
LANGUAGES = {
    'en': {
        'title': 'Free Image to PDF Converter Online - JPG PNG HEIC to PDF | No Sign-up Required',
        'description': 'Convert JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF images to PDF online free. Fast, secure image-to-PDF conversion with no file size limits. Batch convert multiple images to PDF instantly.',
        'main_heading': 'Free Online Image to PDF Converter',
        'subtitle': 'Convert JPG, PNG, HEIC, WEBP images to PDF format instantly - No registration required',
        'upload_button': 'Select Images and Convert to PDF',
        'batch_upload_button': 'Batch Convert to PDF',
        'drag_drop': 'Drag image files here or click to select',
        'drag_drop_batch': 'Drag multiple images here or click to select (Batch PDF Conversion)',
        'supported_formats': 'Supported image formats: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'Maximum file size:',
        'max_files': 'Maximum files:',
        'single_mode': 'Single Image to PDF',
        'batch_mode': 'Batch Images to PDF',
        'feature1_title': '⚡ Lightning-Fast PDF Conversion',
        'feature1_desc': 'Convert your image files to high-quality PDF format in seconds with our optimized processing engine',
        'feature2_title': '🔒 100% Secure & Private',
        'feature2_desc': 'Your files are processed on secure SSL-encrypted servers and automatically deleted after conversion for complete privacy',
        'feature3_title': '💎 Premium Quality Preserved',
        'feature3_desc': 'Original image quality and resolution are perfectly preserved during the conversion process to PDF',
        'faq_title': 'Frequently Asked Questions About Image to PDF Conversion',
        'download_button': 'Download Converted PDF File',
        'language_selector': 'Language',
        # Post-conversion messages
        'conversion_completed': 'Conversion Completed! 🎉',
        'file_converted_successfully': 'has been successfully converted to PDF format.',
        'batch_conversion_completed': 'Batch Conversion Completed! 🎉',
        'files_converted_successfully': 'files have been successfully converted to PDF format.',
        'total_size': 'Total size:',
        'new_conversion': 'New Conversion',
        'download_zip': 'Download ZIP File',
        'converted_files': 'Converted Files:',
        'selected_file': 'Selected file:',
        'selected_files': 'Selected files:',
        'files': 'files',
        # Error messages
        'please_select_file': 'Please select a file',
        'no_file_selected': 'No file selected',
        'only_jpg_jpeg_accepted': 'Only JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF files are accepted',
        'file_too_large': 'File size is too large. Maximum',
        'can_upload': 'MB can be uploaded.',
        'conversion_error': 'An error occurred during conversion:',
        'batch_conversion_error': 'An error occurred during batch conversion:',
        'no_files_converted': 'No files could be converted',
        'max_files_exceeded': 'Maximum',
        'files_can_be_selected': 'files can be selected',
        'file_too_large_max': 'File size too large (Max:',
        'mb_per_file': 'MB per file)',
        'conversion_error_for_file': 'Conversion error',
        # Dynamic content
        'converting': 'Converting...',
        'converting_files': 'Converting files...',
        'per_file': 'per file',
        # PNG to JPG specific texts (kept for context if needed elsewhere)
        'png_to_jpg_title': 'PNG to JPG Converter - Free Online Tool',
        'png_to_jpg_main_heading': 'PNG to JPG Converter',
        'png_to_jpg_subtitle': 'Convert your PNG files to JPG format',
        'png_to_jpg_supported_formats': 'Supported format: PNG',
        'png_to_jpg_download_button': 'Download JPG File',
        'total_converted_data': 'Total Converted Data',
        # Other Tools section
        'other_tools_title': 'Other Tools',
        'other_tools_subtitle': 'More conversion tools for your needs',
        'pdf_tool_title': 'PDF to JPG / PNG',
        'pdf_tool_desc': 'Convert PDF files to images',
        'jpg_png_tool_title': 'JPG ⇄ PNG Converter',
        'jpg_png_tool_desc': 'Convert between JPG and PNG formats',
        'image_pdf_tool_title': 'Image to PDF',
        'image_pdf_tool_desc': 'Convert HEIC, PNG, JPG, WEBP, BMP to PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'Convert between PDF and Word documents',
        'pdf_merge_tool_title': 'Merge PDF Files',
        'pdf_merge_tool_desc': 'Combine multiple PDF files into one',
        'pdf_split_tool_title': 'Split PDF Files',
        'pdf_split_tool_desc': 'Split PDF into multiple files',
        'share_title': 'Share this converter',
        'try_now': 'Try it now'
    },
    'tr': {
        'title': 'Ücretsiz Resim PDF Dönüştürücü - JPG PNG HEIC PDF Çevirici | Kayıt Gerektirmez',
        'description': 'JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF resimlerini ücretsiz PDF\'ye dönüştürün. Hızlı, güvenli resim-PDF çevirici, dosya boyutu sınırı yok. Toplu resim PDF dönüştürme işlemi.',
        'main_heading': 'Ücretsiz Online Resim PDF Dönüştürücü',
        'subtitle': 'JPG, PNG, HEIC, WEBP resimlerini anında PDF formatına çevirin - Kayıt gerekmez',
        'upload_button': 'Resimleri Seç ve PDF\'ye Dönüştür',
        'batch_upload_button': 'Toplu PDF Dönüştürme',
        'drag_drop': 'Resim dosyalarını buraya sürükleyin veya tıklayın',
        'drag_drop_batch': 'Birden fazla resmi buraya sürükleyin veya tıklayın (Toplu PDF Dönüştürme)',
        'supported_formats': 'Desteklenen resim formatları: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'Maksimum dosya boyutu:',
        'max_files': 'Maksimum dosya sayısı:',
        'single_mode': 'Tek Resim PDF\'ye',
        'batch_mode': 'Toplu Resim PDF\'ye',
        'feature1_title': '⚡ Yıldırım Hızında PDF Dönüştürme',
        'feature1_desc': 'Optimize edilmiş işleme motorumuzla resim dosyalarınızı saniyeler içinde yüksek kaliteli PDF formatına dönüştürün',
        'feature2_title': '🔒 %100 Güvenli ve Gizli',
        'feature2_desc': 'Dosyalarınız güvenli SSL şifreli sunucularda işlenir ve tam gizlilik için dönüştürme sonrası otomatik silinir',
        'feature3_title': '💎 Premium Kalite Korunur',
        'feature3_desc': 'Orijinal resim kalitesi ve çözünürlüğü PDF\'ye dönüştürme işlemi sırasında mükemmel şekilde korunur',
        'faq_title': 'Resim PDF Dönüştürme Hakkında Sıkça Sorulan Sorular',
        'download_button': 'Dönüştürülen PDF Dosyasını İndir',
        'language_selector': 'Dil',
        # Post-conversion messages
        'conversion_completed': 'Dönüştürme Tamamlandı! 🎉',
        'file_converted_successfully': 'dosyanız başarıyla PDF formatına dönüştürüldü.',
        'batch_conversion_completed': 'Toplu Dönüştürme Tamamlandı! 🎉',
        'files_converted_successfully': 'dosya başarıyla PDF formatına dönüştürüldü.',
        'total_size': 'Toplam boyut:',
        'new_conversion': 'Yeni Dönüştürme',
        'download_zip': 'ZIP Dosyasını İndir',
        'converted_files': 'Dönüştürülen Dosyalar:',
        'selected_file': 'Seçilen dosya:',
        'selected_files': 'Seçilen dosyalar:',
        'files': 'dosya',
        # Error messages
        'please_select_file': 'Lütfen bir dosya seçin',
        'no_file_selected': 'Dosya seçilmedi',
        'only_jpg_jpeg_accepted': 'Sadece JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF dosyları kabul edilmektedir',
        'file_too_large': 'Dosya boyutu çok büyük. Maksimum',
        'can_upload': 'MB yükleyebilirsiniz.',
        'conversion_error': 'Dönüştürme sırasında hata oluştu:',
        'batch_conversion_error': 'Toplu dönüştürme sırasında hata oluştu:',
        'no_files_converted': 'Hiçbir dosya dönüştürülemedi',
        'max_files_exceeded': 'Maksimum',
        'files_can_be_selected': 'dosya seçebilirsiniz',
        'file_too_large_max': 'Dosya boyutu çok büyük (Maks:',
        'mb_per_file': 'MB dosya başına)',
        'conversion_error_for_file': 'Dönüştürme hatası',
        # Dynamic content
        'converting': 'Dönüştürülüyor...',
        'converting_files': 'Dosyalar dönüştürülüyor...',
        'per_file': 'her dosya',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'PNG\'den JPG\'ye Dönüştürücü - Ücretsiz Online Araç',
        'png_to_jpg_main_heading': 'PNG\'den JPG\'ye Dönüştürücü',
        'png_to_jpg_subtitle': 'PNG dosyalarınızı JPG formatına dönüştürün',
        'png_to_jpg_supported_formats': 'Desteklenen format: PNG',
        'png_to_jpg_download_button': 'JPG Dosyasını İndir',
        'total_converted_data': 'Toplam Dönüştürülen Veri',
        # Other Tools section
        'other_tools_title': 'Diğer Araçlar',
        'other_tools_subtitle': 'İhtiyaçlarınız için daha fazla dönüştürme aracı',
        'pdf_tool_title': 'PDF\'den JPG / PNG\'ye',
        'pdf_tool_desc': 'PDF dosyalarını görüntülere dönüştürün',
        'jpg_png_tool_title': 'JPG ⇄ PNG Dönüştürücü',
        'jpg_png_tool_desc': 'JPG ve PNG formatları arasında dönüştürme',
        'image_pdf_tool_title': 'Resimden PDF\'e',
        'image_pdf_tool_desc': 'HEIC, PNG, JPG, WEBP, BMP\'yi PDF\'ye dönüştürün',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'PDF ve Word belgeleri arasında dönüştürme',
        'pdf_merge_tool_title': 'PDF Dosyalarını Birleştir',
        'pdf_merge_tool_desc': 'Birden fazla PDF dosyasını tek bir dosyada birleştirin',
        'pdf_split_tool_title': 'PDF Dosyalarını Böl',
        'pdf_split_tool_desc': 'PDF\'yi birden fazla dosyaya bölün',
        'share_title': 'Bu dönüştürücüyü paylaş',
        'try_now': 'Şimdi deneyin'
    },
    'es': {
        'title': 'Convertidor Gratuito de Imagen a PDF Online - JPG PNG HEIC a PDF | Sin Registro',
        'description': 'Convierte imágenes JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF a PDF gratis online. Conversión rápida y segura de imagen-a-PDF sin límites. Convierte múltiples imágenes a PDF por lotes.',
        'main_heading': 'Convertidor Gratuito Online de Imagen a PDF',
        'subtitle': 'Convierte imágenes JPG, PNG, HEIC, WEBP a formato PDF al instante - Sin registro requerido',
        'upload_button': 'Seleccionar Imágenes y Convertir a PDF',
        'batch_upload_button': 'Conversión Masiva a PDF',
        'drag_drop': 'Arrastra archivos de imagen aquí o haz clic para seleccionar',
        'drag_drop_batch': 'Arrastra múltiples imágenes aquí o haz clic para seleccionar (Conversión Masiva PDF)',
        'supported_formats': 'Formatos de imagen compatibles: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'Tamaño máximo de archivo:',
        'max_files': 'Archivos máximos:',
        'single_mode': 'Imagen Individual a PDF',
        'batch_mode': 'Imágenes Masivas a PDF',
        'feature1_title': '⚡ Conversión PDF Ultra Rápida',
        'feature1_desc': 'Convierte tus archivos de imagen a formato PDF de alta calidad en segundos con nuestro motor de procesamiento optimizado',
        'feature2_title': '🔒 100% Seguro y Privado',
        'feature2_desc': 'Tus archivos se procesan en servidores seguros con cifrado SSL y se eliminan automáticamente tras la conversión para total privacidad',
        'feature3_title': '💎 Calidad Premium Preservada',
        'feature3_desc': 'La calidad original y resolución de imagen se preserva perfectamente durante el proceso de conversión a PDF',
        'faq_title': 'Preguntas Frecuentes sobre Conversión de Imagen a PDF',
        'download_button': 'Descargar Archivo PDF Convertido',
        'language_selector': 'Idioma',
        # Post-conversion messages
        'conversion_completed': 'Conversión Completada! 🎉',
        'file_converted_successfully': 'ha sido convertido exitosamente a formato PDF.',
        'batch_conversion_completed': 'Conversión por Lotes Completada! 🎉',
        'files_converted_successfully': 'archivos han sido convertidos exitosamente a formato PDF.',
        'total_size': 'Tamaño total:',
        'new_conversion': 'Nueva Conversión',
        'download_zip': 'Descargar Archivo ZIP',
        'converted_files': 'Archivos Convertidos:',
        'selected_file': 'Archivo seleccionado:',
        'selected_files': 'Archivos seleccionados:',
        'files': 'archivos',
        # Error messages
        'please_select_file': 'Por favor selecciona un archivo',
        'no_file_selected': 'No se seleccionó archivo',
        'only_jpg_jpeg_accepted': 'Solo se aceptan archivos JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF',
        'file_too_large': 'El archivo es demasiado grande. Máximo',
        'can_upload': 'MB se puede subir.',
        'conversion_error': 'Ocurrió un error durante la conversión:',
        'batch_conversion_error': 'Ocurrió un error durante la conversión por lotes:',
        'no_files_converted': 'No se pudieron convertir archivos',
        'max_files_exceeded': 'Máximo',
        'files_can_be_selected': 'archivos se pueden seleccionar',
        'file_too_large_max': 'Archivo demasiado grande (Máx:',
        'mb_per_file': 'MB por archivo)',
        'conversion_error_for_file': 'Error de conversión',
        # Dynamic content
        'converting': 'Convirtiendo...',
        'converting_files': 'Convirtiendo archivos...',
        'per_file': 'por archivo',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'Conversor PNG a JPG - Herramienta Online Gratuita',
        'png_to_jpg_main_heading': 'Conversor PNG a JPG',
        'png_to_jpg_subtitle': 'Convierte tus archivos PNG a formato JPG',
        'png_to_jpg_supported_formats': 'Formato compatible: PNG',
        'png_to_jpg_download_button': 'Descargar Archivo JPG',
        'total_converted_data': 'Total de Datos Convertidos',
        # Other Tools section
        'other_tools_title': 'Otras Herramientas',
        'other_tools_subtitle': 'Más herramientas de conversión para tus necesidades',
        'pdf_tool_title': 'PDF a JPG / PNG',
        'pdf_tool_desc': 'Convierte archivos PDF a imágenes',
        'jpg_png_tool_title': 'Convertidor JPG ⇄ PNG',
        'jpg_png_tool_desc': 'Convierte entre formatos JPG y PNG',
        'image_pdf_tool_title': 'Imagen a PDF',
        'image_pdf_tool_desc': 'Convierte HEIC, PNG, JPG, WEBP, BMP a PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'Convierte entre documentos PDF y Word',
        'pdf_merge_tool_title': 'Fusionar Archivos PDF',
        'pdf_merge_tool_desc': 'Combina múltiples archivos PDF en uno solo',
        'pdf_split_tool_title': 'Dividir Archivos PDF',
        'pdf_split_tool_desc': 'Divide un PDF en varios archivos',
        'share_title': 'Compartir este convertidor',
        'try_now': 'Pruébalo ahora'
    },
    'de': {
        'title': 'Kostenloser Bild zu PDF Konverter Online - JPG PNG HEIC zu PDF | Ohne Anmeldung',
        'description': 'JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF Bilder kostenlos online zu PDF konvertieren. Schnelle, sichere Bild-zu-PDF Konvertierung ohne Größenlimits. Batch-Konvertierung mehrerer Bilder zu PDF.',
        'main_heading': 'Kostenloser Online Bild zu PDF Konverter',
        'subtitle': 'JPG, PNG, HEIC, WEBP Bilder sofort zu PDF konvertieren - Keine Registrierung erforderlich',
        'upload_button': 'Bilder Auswählen und zu PDF Konvertieren',
        'batch_upload_button': 'Stapel-PDF-Konvertierung',
        'drag_drop': 'Bilddateien hier hinziehen oder klicken zum Auswählen',
        'drag_drop_batch': 'Mehrere Bilder hier hinziehen oder klicken zum Auswählen (Stapel-PDF-Konvertierung)',
        'supported_formats': 'Unterstützte Bildformate: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'Maximale Dateigröße:',
        'max_files': 'Maximale Dateien:',
        'single_mode': 'Einzelbild zu PDF',
        'batch_mode': 'Stapelbilder zu PDF',
        'feature1_title': '⚡ Blitzschnelle PDF-Konvertierung',
        'feature1_desc': 'Konvertieren Sie Ihre Bilddateien mit unserer optimierten Verarbeitungs-Engine in Sekunden zu hochqualitativem PDF-Format',
        'feature2_title': '🔒 100% Sicher und Privat',
        'feature2_desc': 'Ihre Dateien werden auf sicheren SSL-verschlüsselten Servern verarbeitet und nach der Konvertierung automatisch für komplette Privatsphäre gelöscht',
        'feature3_title': '💎 Premium-Qualität Erhalten',
        'feature3_desc': 'Originale Bildqualität und Auflösung werden während des PDF-Konvertierungsprozesses perfekt erhalten',
        'faq_title': 'Häufig Gestellte Fragen zur Bild-zu-PDF-Konvertierung',
        'download_button': 'Konvertierte PDF-Datei Herunterladen',
        'language_selector': 'Sprache',
        # Post-conversion messages
        'conversion_completed': 'Konvertierung Abgeschlossen! 🎉',
        'file_converted_successfully': 'wurde erfolgreich in PDF-Format konvertiert.',
        'batch_conversion_completed': 'Stapel-Konvertierung Abgeschlossen! 🎉',
        'files_converted_successfully': 'Dateien wurden erfolgreich in PDF-Format konvertiert.',
        'total_size': 'Gesamtgröße:',
        'new_conversion': 'Neue Konvertierung',
        'download_zip': 'ZIP-Datei Herunterladen',
        'converted_files': 'Konvertierte Dateien:',
        'selected_file': 'Ausgewählte Datei:',
        'selected_files': 'Ausgewählte Dateien:',
        'files': 'Dateien',
        # Error messages
        'please_select_file': 'Bitte wählen Sie eine Datei',
        'no_file_selected': 'Keine Datei ausgewählt',
        'only_jpg_jpeg_accepted': 'Nur JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF Dateien werden akzeptiert',
        'file_too_large': 'Datei ist zu groß. Maximum',
        'can_upload': 'MB können hochgeladen werden.',
        'conversion_error': 'Ein Fehler ist bei der Konvertierung aufgetreten:',
        'batch_conversion_error': 'Ein Fehler ist bei der Stapel-Konvertierung aufgetreten:',
        'no_files_converted': 'Keine Dateien konnten konvertiert werden',
        'max_files_exceeded': 'Maximum',
        'files_can_be_selected': 'Dateien können ausgewählt werden',
        'file_too_large_max': 'Datei zu groß (Max:',
        'mb_per_file': 'MB pro Datei)',
        'conversion_error_for_file': 'Konvertierungsfehler',
        # Dynamic content
        'converting': 'Konvertiere...',
        'converting_files': 'Konvertiere Dateien...',
        'per_file': 'pro Datei',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'PNG zu JPG Konverter - Kostenloses Online-Tool',
        'png_to_jpg_main_heading': 'PNG zu JPG Konverter',
        'png_to_jpg_subtitle': 'Konvertieren Sie Ihre PNG-Dateien in JPG-Format',
        'png_to_jpg_supported_formats': 'Unterstütztes Format: PNG',
        'png_to_jpg_download_button': 'JPG-Datei Herunterladen',
        'total_converted_data': 'Insgesamt Konvertierte Daten',
        # Other Tools section
        'other_tools_title': 'Andere Tools',
        'other_tools_subtitle': 'Weitere Konvertierungstools für Ihre Bedürfnisse',
        'pdf_tool_title': 'PDF zu JPG / PNG',
        'pdf_tool_desc': 'PDF-Dateien in Bilder konvertieren',
        'jpg_png_tool_title': 'JPG ⇄ PNG Konverter',
        'jpg_png_tool_desc': 'Konvertieren zwischen JPG- und PNG-Formaten',
        'image_pdf_tool_title': 'Bild zu PDF',
        'image_pdf_tool_desc': 'HEIC, PNG, JPG, WEBP, BMP in PDF konvertieren',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'Konvertieren zwischen PDF- und Word-Dokumenten',
        'pdf_merge_tool_title': 'PDF-Dateien zusammenführen',
        'pdf_merge_tool_desc': 'Mehrere PDF-Dateien zu einer zusammenführen',
        'pdf_split_tool_title': 'PDF-Dateien aufteilen',
        'pdf_split_tool_desc': 'PDF in mehrere Dateien aufteilen',
        'share_title': 'Diesen Konverter teilen',
        'try_now': 'Jetzt ausprobieren'
    },
    'fr': {
        'title': 'Convertisseur Gratuit Image en PDF En Ligne - JPG PNG HEIC vers PDF | Sans Inscription',
        'description': 'Convertissez images JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF en PDF gratuit en ligne. Conversion rapide et sécurisée image-vers-PDF sans limites. Convertissez plusieurs images en PDF par lots.',
        'main_heading': 'Convertisseur Gratuit En Ligne Image en PDF',
        'subtitle': 'Convertissez images JPG, PNG, HEIC, WEBP au format PDF instantanément - Aucune inscription requise',
        'upload_button': 'Sélectionner Images et Convertir en PDF',
        'batch_upload_button': 'Conversion Massive en PDF',
        'drag_drop': 'Glissez les fichiers d\'image ici ou cliquez pour sélectionner',
        'drag_drop_batch': 'Glissez plusieurs images ici ou cliquez pour sélectionner (Conversion Massive PDF)',
        'supported_formats': 'Formats d\'image supportés: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'Taille maximale du fichier:',
        'max_files': 'Fichiers maximum:',
        'single_mode': 'Image Unique en PDF',
        'batch_mode': 'Images Multiples en PDF',
        'feature1_title': '⚡ Conversion PDF Ultra-Rapide',
        'feature1_desc': 'Convertissez vos fichiers d\'image en format PDF haute qualité en quelques secondes avec notre moteur de traitement optimisé',
        'feature2_title': '🔒 100% Sécurisé et Privé',
        'feature2_desc': 'Vos fichiers sont traités sur des serveurs sécurisés avec chiffrement SSL et supprimés automatiquement après conversion pour une confidentialité totale',
        'feature3_title': '💎 Qualité Premium Préservée',
        'feature3_desc': 'La qualité d\'image originale et la résolution sont parfaitement préservées durant le processus de conversion en PDF',
        'faq_title': 'Questions Fréquemment Posées sur la Conversion Image en PDF',
        'download_button': 'Télécharger le Fichier PDF Converti',
        'language_selector': 'Langue',
        # Post-conversion messages
        'conversion_completed': 'Conversion Terminée! 🎉',
        'file_converted_successfully': 'a été converti avec succès au format PDF.',
        'batch_conversion_completed': 'Conversion par Lots Terminée! 🎉',
        'files_converted_successfully': 'fichiers ont été convertis avec succès au format PDF.',
        'total_size': 'Taille totale:',
        'new_conversion': 'Nouvelle Conversion',
        'download_zip': 'Télécharger le Fichier ZIP',
        'converted_files': 'Fichiers Convertis:',
        'selected_file': 'Fichier sélectionné:',
        'selected_files': 'Fichiers sélectionnés:',
        'files': 'fichiers',
        # Error messages
        'please_select_file': 'Veuillez sélectionner un fichier',
        'no_file_selected': 'Aucun fichier sélectionné',
        'only_jpg_jpeg_accepted': 'Seuls les fichiers JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF sont acceptés',
        'file_too_large': 'Le fichier est trop volumineux. Maximum',
        'can_upload': 'MB peuvent être téléchargés.',
        'conversion_error': 'Une erreur est survenue lors de la conversion:',
        'batch_conversion_error': 'Une erreur est survenue lors de la conversion par lots:',
        'no_files_converted': 'Aucun fichier n\'a pu être converti',
        'max_files_exceeded': 'Maximum',
        'files_can_be_selected': 'fichiers peuvent être sélectionnés',
        'file_too_large_max': 'Fichier trop volumineux (Max:',
        'mb_per_file': 'MB par fichier)',
        'conversion_error_for_file': 'Erreur de conversion',
        # Dynamic content
        'converting': 'Conversion...',
        'converting_files': 'Conversion des fichiers...',
        'per_file': 'par fichier',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'Convertisseur PNG vers JPG - Outil en Ligne Gratuit',
        'png_to_jpg_main_heading': 'Convertisseur PNG vers JPG',
        'png_to_jpg_subtitle': 'Convertissez vos fichiers PNG au format JPG',
        'png_to_jpg_supported_formats': 'Format supporté: PNG',
        'png_to_jpg_download_button': 'Télécharger le Fichier JPG',
        'total_converted_data': 'Total des Données Converties',
        # Other Tools section
        'other_tools_title': 'Autres Outils',
        'other_tools_subtitle': 'Plus d\'outils de conversion pour vos besoins',
        'pdf_tool_title': 'PDF vers JPG / PNG',
        'pdf_tool_desc': 'Convertir les fichiers PDF en images',
        'jpg_png_tool_title': 'Convertisseur JPG ⇄ PNG',
        'jpg_png_tool_desc': 'Convertir entre les formats JPG et PNG',
        'image_pdf_tool_title': 'Image vers PDF',
        'image_pdf_tool_desc': 'Convertir HEIC, PNG, JPG, WEBP, BMP en PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'Convertir entre documents PDF et Word',
        'pdf_merge_tool_title': 'Fusionner des fichiers PDF',
        'pdf_merge_tool_desc': 'Combiner plusieurs fichiers PDF en un seul',
        'pdf_split_tool_title': 'Diviser des fichiers PDF',
        'pdf_split_tool_desc': 'Diviser un PDF en plusieurs fichiers',
        'share_title': 'Partager ce convertisseur',
        'try_now': 'Essayez maintenant'
    },
    'ar': {
        'title': 'محول مجاني للصور إلى PDF أونلاين - JPG PNG HEIC إلى PDF | بدون تسجيل',
        'description': 'حول صور JPG، JPEG، PNG، HEIC، WEBP، BMP، TIFF إلى PDF مجاناً أونلاين. تحويل سريع وآمن من صورة-إلى-PDF بدون حدود حجم. تحويل مجموعي لعدة صور إلى PDF فوراً.',
        'main_heading': 'محول مجاني أونلاين للصور إلى PDF',
        'subtitle': 'حول صور JPG، PNG، HEIC، WEBP إلى تنسيق PDF فوراً - لا يتطلب تسجيل',
        'upload_button': 'اختر الصور وحولها إلى PDF',
        'batch_upload_button': 'تحويل مجموعي إلى PDF',
        'drag_drop': 'اسحب ملفات الصور هنا أو انقر للاختيار',
        'drag_drop_batch': 'اسحب عدة صور هنا أو انقر للاختيار (تحويل مجموعي PDF)',
        'supported_formats': 'تنسيقات الصور المدعومة: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'الحد الأقصى لحجم الملف:',
        'max_files': 'الحد الأقصى للملفات:',
        'single_mode': 'صورة واحدة إلى PDF',
        'batch_mode': 'صور متعددة إلى PDF',
        'feature1_title': '⚡ تحويل PDF فائق السرعة',
        'feature1_desc': 'حول ملفات الصور إلى تنسيق PDF عالي الجودة في ثوانٍ باستخدام محرك المعالجة المحسّن لدينا',
        'feature2_title': '🔒 آمن وخاص 100%',
        'feature2_desc': 'تتم معالجة ملفاتك على خوادم آمنة مشفرة بـ SSL وحذفها تلقائياً بعد التحويل للخصوصية الكاملة',
        'feature3_title': '💎 جودة ممتازة محفوظة',
        'feature3_desc': 'جودة الصورة الأصلية والدقة محفوظة بشكل مثالي أثناء عملية التحويل إلى PDF',
        'faq_title': 'الأسئلة الشائعة حول تحويل الصور إلى PDF',
        'download_button': 'تحميل ملف PDF المحول',
        'language_selector': 'اللغة',
        # Post-conversion messages
        'conversion_completed': 'تم التحويل بنجاح! 🎉',
        'file_converted_successfully': 'تم تحويله بنجاح إلى تنسيق PDF.',
        'batch_conversion_completed': 'تم التحويل المجموعي بنجاح! 🎉',
        'files_converted_successfully': 'ملفات تم تحويلها بنجاح إلى تنسيق PDF.',
        'total_size': 'الحجم الإجمالي:',
        'new_conversion': 'تحويل جديد',
        'download_zip': 'تحميل ملف ZIP',
        'converted_files': 'الملفات المحولة:',
        'selected_file': 'الملف المحدد:',
        'selected_files': 'الملفات المحددة:',
        'files': 'ملفات',
        # Error messages
        'please_select_file': 'يرجى اختيار ملف',
        'no_file_selected': 'لم يتم اختيار ملف',
        'only_jpg_jpeg_accepted': 'يتم قبول ملفات JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF فقط',
        'file_too_large': 'حجم الملف كبير جداً. الحد الأقصى',
        'can_upload': 'ميجابايت يمكن رفعها.',
        'conversion_error': 'حدث خطأ أثناء التحويل:',
        'batch_conversion_error': 'حدث خطأ أثناء التحويل المجموعي:',
        'no_files_converted': 'لم يتم تحويل أي ملفات',
        'max_files_exceeded': 'الحد الأقصى',
        'files_can_be_selected': 'ملفات يمكن اختيارها',
        'file_too_large_max': 'حجم الملف كبير جداً (الحد الأقصى:',
        'mb_per_file': 'ميجابايت لكل ملف)',
        'conversion_error_for_file': 'خطأ في التحويل',
        # Dynamic content
        'converting': 'جاري التحويل...',
        'converting_files': 'جاري تحويل الملفات...',
        'per_file': 'لكل ملف',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'محول PNG إلى JPG - أداة مجانية عبر الإنترنت',
        'png_to_jpg_main_heading': 'محول PNG إلى JPG',
        'png_to_jpg_subtitle': 'قم بتحويل ملفات PNG إلى تنسيق JPG',
        'png_to_jpg_supported_formats': 'التنسيق المدعوم: PNG',
        'png_to_jpg_download_button': 'تحميل ملف JPG',
        'total_converted_data': 'إجمالي البيانات المحولة',
        # Other Tools section
        'other_tools_title': 'أدوات أخرى',
        'other_tools_subtitle': 'المزيد من أدوات التحويل لاحتياجاتك',
        'pdf_tool_title': 'PDF إلى JPG / PNG',
        'pdf_tool_desc': 'تحويل ملفات PDF إلى صور',
        'jpg_png_tool_title': 'محول JPG ⇄ PNG',
        'jpg_png_tool_desc': 'التحويل بين تنسيقات JPG و PNG',
        'image_pdf_tool_title': 'صورة إلى PDF',
        'image_pdf_tool_desc': 'تحويل HEIC, PNG, JPG, WEBP, BMP إلى PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'التحويل بين مستندات PDF و Word',
        'pdf_merge_tool_title': 'دمج ملفات PDF',
        'pdf_merge_tool_desc': 'دمج ملفات PDF متعددة في ملف واحد',
        'pdf_split_tool_title': 'تقسيم ملفات PDF',
        'pdf_split_tool_desc': 'تقسيم PDF إلى ملفات متعددة',
        'share_title': 'شارك هذا المحول',
        'try_now': 'جربه الآن'
    },
    'ru': {
        'title': 'Бесплатный Конвертер Изображений в PDF Онлайн - JPG PNG HEIC в PDF | Без Регистрации',
        'description': 'Конвертируйте изображения JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF в PDF бесплатно онлайн. Быстрое, безопасное преобразование изображение-в-PDF без ограничений. Пакетное преобразование нескольких изображений в PDF.',
        'main_heading': 'Бесплатный Онлайн Конвертер Изображений в PDF',
        'subtitle': 'Конвертируйте изображения JPG, PNG, HEIC, WEBP в формат PDF мгновенно - Регистрация не требуется',
        'upload_button': 'Выбрать Изображения и Конвертировать в PDF',
        'batch_upload_button': 'Пакетная Конвертация в PDF',
        'drag_drop': 'Перетащите файлы изображений сюда или нажмите для выбора',
        'drag_drop_batch': 'Перетащите несколько изображений сюда или нажмите для выбора (Пакетная PDF Конвертация)',
        'supported_formats': 'Поддерживаемые форматы изображений: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'Максимальный размер файла:',
        'max_files': 'Максимум файлов:',
        'single_mode': 'Одно Изображение в PDF',
        'batch_mode': 'Пакет Изображений в PDF',
        'feature1_title': '⚡ Молниеносная PDF Конвертация',
        'feature1_desc': 'Конвертируйте ваши файлы изображений в высококачественный PDF формат за секунды с нашим оптимизированным движком обработки',
        'feature2_title': '🔒 100% Безопасно и Приватно',
        'feature2_desc': 'Ваши файлы обрабатываются на безопасных SSL-зашифрованных серверах и автоматически удаляются после конвертации для полной приватности',
        'feature3_title': '💎 Премиум Качество Сохранено',
        'feature3_desc': 'Оригинальное качество изображения и разрешение идеально сохраняются во время процесса конвертации в PDF',
        'faq_title': 'Часто Задаваемые Вопросы о Конвертации Изображений в PDF',
        'download_button': 'Скачать Конвертированный PDF Файл',
        'language_selector': 'Язык',
        # Post-conversion messages
        'conversion_completed': 'Конвертация Завершена! 🎉',
        'file_converted_successfully': 'был успешно конвертирован в формат PDF.',
        'batch_conversion_completed': 'Пакетная Конвертация Завершена! 🎉',
        'files_converted_successfully': 'файлов было успешно конвертировано в формат PDF.',
        'total_size': 'Общий размер:',
        'new_conversion': 'Новая Конвертация',
        'download_zip': 'Скачать ZIP Файл',
        'converted_files': 'Конвертированные Файлы:',
        'selected_file': 'Выбранный файл:',
        'selected_files': 'Выбранные файлы:',
        'files': 'файлов',
        # Error messages
        'please_select_file': 'Пожалуйста, выберите файл',
        'no_file_selected': 'Файл не выбран',
        'only_jpg_jpeg_accepted': 'Принимаются только файлы JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF',
        'file_too_large': 'Файл слишком большой. Максимум',
        'can_upload': 'МБ можно загрузить.',
        'conversion_error': 'Произошла ошибка при конвертации:',
        'batch_conversion_error': 'Произошла ошибка при пакетной конвертации:',
        'no_files_converted': 'Не удалось конвертировать файлы',
        'max_files_exceeded': 'Максимум',
        'files_can_be_selected': 'файлов можно выбрать',
        'file_too_large_max': 'Файл слишком большой (Макс:',
        'mb_per_file': 'МБ на файл)',
        'conversion_error_for_file': 'Ошибка конвертации',
        # Dynamic content
        'converting': 'Конвертация...',
        'converting_files': 'Конвертация файлов...',
        'per_file': 'на файл',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'Конвертер PNG в JPG - Бесплатный Онлайн Инструмент',
        'png_to_jpg_main_heading': 'Конвертер PNG в JPG',
        'png_to_jpg_subtitle': 'Конвертируйте ваши PNG файлы в JPG формат',
        'png_to_jpg_supported_formats': 'Поддерживаемый формат: PNG',
        'png_to_jpg_download_button': 'Скачать JPG Файл',
        'total_converted_data': 'Всего Конвертированных Данных',
        # Other Tools section
        'other_tools_title': 'Другие Инструменты',
        'other_tools_subtitle': 'Больше инструментов конвертации для ваших нужд',
        'pdf_tool_title': 'PDF в JPG / PNG',
        'pdf_tool_desc': 'Конвертировать PDF файлы в изображения',
        'jpg_png_tool_title': 'Конвертер JPG ⇄ PNG',
        'jpg_png_tool_desc': 'Конвертация между форматами JPG и PNG',
        'image_pdf_tool_title': 'Изображение в PDF',
        'image_pdf_tool_desc': 'Конвертировать HEIC, PNG, JPG, WEBP, BMP в PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'Конвертация между документами PDF и Word',
        'pdf_merge_tool_title': 'Объединить PDF Файлы',
        'pdf_merge_tool_desc': 'Объединить несколько PDF файлов в один',
        'pdf_split_tool_title': 'Разделить PDF Файлы',
        'pdf_split_tool_desc': 'Разделить PDF на несколько файлов',
        'share_title': 'Поделиться этим конвертером',
        'try_now': 'Попробовать сейчас'
    },
    'zh': {
        'title': '免费在线图片转PDF转换器 - JPG PNG HEIC转PDF | 无需注册',
        'description': '免费在线将JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF图片转换为PDF。快速安全的图片转PDF转换，无文件大小限制。批量转换多张图片为PDF。',
        'main_heading': '免费在线图片转PDF转换器',
        'subtitle': '即时将JPG, PNG, HEIC, WEBP图片转换为PDF格式 - 无需注册',
        'upload_button': '选择图片并转换为PDF',
        'batch_upload_button': '批量PDF转换',
        'drag_drop': '将图片文件拖到此处或点击选择',
        'drag_drop_batch': '将多张图片拖到此处或点击选择（批量PDF转换）',
        'supported_formats': '支持的图片格式：JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': '最大文件大小：',
        'max_files': '最大文件数：',
        'single_mode': '单张图片转PDF',
        'batch_mode': '批量图片转PDF',
        'feature1_title': '⚡ 闪电般PDF转换',
        'feature1_desc': '使用我们优化的处理引擎，在几秒钟内将您的图片文件转换为高质量PDF格式',
        'feature2_title': '🔒 100%安全私密',
        'feature2_desc': '您的文件在安全的SSL加密服务器上处理，转换后自动删除，确保完全隐私',
        'feature3_title': '💎 顶级质量保持',
        'feature3_desc': '原始图片质量和分辨率在PDF转换过程中得到完美保持',
        'faq_title': '关于图片转PDF转换的常见问题',
        'download_button': '下载转换后的PDF文件',
        'language_selector': '语言',
        # Post-conversion messages
        'conversion_completed': '转换完成！ 🎉',
        'file_converted_successfully': '已成功转换为PDF格式。',
        'batch_conversion_completed': '批量转换完成！ 🎉',
        'files_converted_successfully': '个文件已成功转换为PDF格式。',
        'total_size': '总大小：',
        'new_conversion': '新转换',
        'download_zip': '下载ZIP文件',
        'converted_files': '已转换文件：',
        'selected_file': '已选择文件：',
        'selected_files': '已选择文件：',
        'files': '文件',
        # Error messages
        'please_select_file': '请选择一个文件',
        'no_file_selected': '未选择文件',
        'only_jpg_jpeg_accepted': '只接受JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF文件',
        'file_too_large': '文件太大。最大',
        'can_upload': 'MB可以上传。',
        'conversion_error': '转换过程中发生错误：',
        'batch_conversion_error': '批量转换过程中发生错误：',
        'no_files_converted': '没有文件被转换',
        'max_files_exceeded': '最多',
        'files_can_be_selected': '个文件可以被选择',
        'file_too_large_max': '文件太大（最大：',
        'mb_per_file': 'MB每个文件）',
        'conversion_error_for_file': '转换错误',
        # Dynamic content
        'converting': '转换中...',
        'converting_files': '转换文件中...',
        'per_file': '每个文件',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'PNG转JPG转换器 - 免费在线工具',
        'png_to_jpg_main_heading': 'PNG转JPG转换器',
        'png_to_jpg_subtitle': '将您的PNG文件转换为JPG格式',
        'png_to_jpg_supported_formats': '支持的格式：PNG',
        'png_to_jpg_download_button': '下载JPG文件',
        'total_converted_data': '总转换数据',
        # Other Tools section
        'other_tools_title': '其他工具',
        'other_tools_subtitle': '满足您需求的更多转换工具',
        'pdf_tool_title': 'PDF转JPG / PNG',
        'pdf_tool_desc': '将PDF文件转换为图像',
        'jpg_png_tool_title': 'JPG ⇄ PNG 转换器',
        'jpg_png_tool_desc': '在JPG和PNG格式之间转换',
        'image_pdf_tool_title': '图像转PDF',
        'image_pdf_tool_desc': '将HEIC, PNG, JPG, WEBP, BMP转换为PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': '在PDF和Word文档之间转换',
        'pdf_merge_tool_title': '合并PDF文件',
        'pdf_merge_tool_desc': '将多个PDF文件合并为一个',
        'pdf_split_tool_title': '拆分PDF文件',
        'pdf_split_tool_desc': '将PDF拆分为多个文件',
        'share_title': '分享此转换器',
        'try_now': '立即尝试'
    },
    'hi': {
        'title': 'मुफ्त ऑनलाइन इमेज से PDF कन्वर्टर - JPG PNG HEIC से PDF | पंजीकरण की आवश्यकता नहीं',
        'description': 'JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF इमेज को मुफ्त में ऑनलाइन PDF में कन्वर्ट करें। तेज़, सुरक्षित इमेज-से-PDF कन्वर्जन बिना साइज़ लिमिट। एक साथ कई इमेज को PDF में बैच कन्वर्ट करें।',
        'main_heading': 'मुफ्त ऑनलाइन इमेज से PDF कन्वर्टर',
        'subtitle': 'JPG, PNG, HEIC, WEBP इमेज को तुरंत PDF फॉर्मेट में कन्वर्ट करें - पंजीकरण की आवश्यकता नहीं',
        'upload_button': 'इमेज चुनें और PDF में कन्वर्ट करें',
        'batch_upload_button': 'बैच PDF कन्वर्जन',
        'drag_drop': 'इमेज फाइलें यहाँ खींचें या चुनने के लिए क्लिक करें',
        'drag_drop_batch': 'कई इमेज यहाँ खींचें या चुनने के लिए क्लिक करें (बैच PDF कन्वर्जन)',
        'supported_formats': 'समर्थित इमेज फॉर्मेट: JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF',
        'max_size': 'अधिकतम फाइल साइज़:',
        'max_files': 'अधिकतम फाइलें:',
        'single_mode': 'एकल इमेज से PDF',
        'batch_mode': 'बैच इमेज से PDF',
        'feature1_title': '⚡ बिजली की तरह PDF कन्वर्जन',
        'feature1_desc': 'हमारे अनुकूलित प्रोसेसिंग इंजन के साथ सेकंडों में अपनी इमेज फाइलों को उच्च गुणवत्ता वाले PDF फॉर्मेट में कन्वर्ट करें',
        'feature2_title': '🔒 100% सुरक्षित और निजी',
        'feature2_desc': 'आपकी फाइलें सुरक्षित SSL एन्क्रिप्टेड सर्वर पर प्रोसेस होती हैं और पूर्ण गोपनीयता के लिए कन्वर्जन के बाद स्वचालित रूप से हटा दी जाती हैं',
        'feature3_title': '💎 प्रीमियम गुणवत्ता संरक्षित',
        'feature3_desc': 'मूल इमेज गुणवत्ता और रिज़ॉल्यूशन PDF कन्वर्जन प्रक्रिया के दौरान पूर्ण रूप से संरक्षित रहती है',
        'faq_title': 'इमेज से PDF कन्वर्जन के बारे में अक्सर पूछे जाने वाले प्रश्न',
        'download_button': 'कन्वर्ट की गई PDF फाइल डाउनलोड करें',
        'language_selector': 'भाषा',
        # Post-conversion messages
        'conversion_completed': 'Conversion Completed! 🎉',
        'file_converted_successfully': 'has been successfully converted to PDF format.',
        'batch_conversion_completed': 'Batch Conversion Completed! 🎉',
        'files_converted_successfully': 'files have been successfully converted to PDF format.',
        'total_size': 'Total size:',
        'new_conversion': 'New Conversion',
        'download_zip': 'Download ZIP File',
        'converted_files': 'Converted Files:',
        'selected_file': 'Selected file:',
        'selected_files': 'Selected files:',
        'files': 'files',
        # Error messages
        'please_select_file': 'Please select a file',
        'no_file_selected': 'No file selected',
        'only_jpg_jpeg_accepted': 'Only JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF files are accepted',
        'file_too_large': 'File size is too large. Maximum',
        'can_upload': 'MB can be uploaded.',
        'conversion_error': 'An error occurred during conversion:',
        'batch_conversion_error': 'An error occurred during batch conversion:',
        'no_files_converted': 'No files could be converted',
        'max_files_exceeded': 'Maximum',
        'files_can_be_selected': 'files can be selected',
        'file_too_large_max': 'File size too large (Max:',
        'mb_per_file': 'MB per file)',
        'conversion_error_for_file': 'Conversion error',
        # Dynamic content
        'converting': 'Converting...',
        'converting_files': 'Converting files...',
        'per_file': 'per file',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'PNG to JPG Converter - Free Online Tool',
        'png_to_jpg_main_heading': 'PNG to JPG Converter',
        'png_to_jpg_subtitle': 'Convert your PNG files to JPG format',
        'png_to_jpg_supported_formats': 'Supported format: PNG',
        'png_to_jpg_download_button': 'Download JPG File',
        'total_converted_data': 'Total Converted Data',
        # Other Tools section
        'other_tools_title': 'अन्य उपकरण',
        'other_tools_subtitle': 'आपकी आवश्यकताओं के लिए और भी रूपांतरण उपकरण',
        'pdf_tool_title': 'PDF से JPG / PNG',
        'pdf_tool_desc': 'PDF फाइलों को छवियों में बदलें',
        'jpg_png_tool_title': 'JPG ⇄ PNG कन्वर्टर',
        'jpg_png_tool_desc': 'JPG और PNG प्रारूपों के बीच रूपांतरण',
        'image_pdf_tool_title': 'छवि से PDF',
        'image_pdf_tool_desc': 'HEIC, PNG, JPG, WEBP, BMP को PDF में बदलें',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'PDF और Word दस्तावेज़ों के बीच रूपांतरण',
        'pdf_merge_tool_title': 'PDF फाइलें मर्ज करें',
        'pdf_merge_tool_desc': 'कई PDF को एक फाइल में मिलाएं',
        'pdf_split_tool_title': 'PDF फाइलें विभाजित करें',
        'pdf_split_tool_desc': 'PDF को कई फाइलों में विभाजित करें',
        'share_title': 'इस कन्वर्टर को साझा करें',
        'try_now': 'अभी आज़माएं'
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
            'question': 'How to convert JPG, PNG, HEIC images to PDF online for free?',
            'answer': 'Converting images to PDF is simple: 1) Select your JPG, PNG, HEIC, WEBP, BMP, or TIFF files using our drag-and-drop interface 2) Choose single or batch conversion mode 3) Click convert and download your PDF instantly. No registration required, completely free with no watermarks.'
        },
        {
            'question': 'Is this image to PDF converter safe and secure?',
            'answer': 'Yes, our online image to PDF converter uses 256-bit SSL encryption to protect your files. All uploaded images are automatically deleted from our servers within 1 hour. We never store, share, or access your files. Your privacy and data security are our top priorities.'
        },
        {
            'question': 'What image formats can I convert to PDF?',
            'answer': 'Our converter supports all major image formats: JPG/JPEG, PNG, HEIC (iPhone photos), WEBP, BMP, TIFF. You can convert single images or batch convert multiple images to PDF in one go. All formats maintain their original quality in the PDF output.'
        },
        {
            'question': 'Can I convert multiple images to PDF at once (batch conversion)?',
            'answer': 'Yes! Our batch image to PDF converter allows you to select and convert up to 20 images simultaneously. Simply switch to "Batch Mode", select multiple files, and get a single PDF with all your images or individual PDFs zipped together.'
        },
        {
            'question': 'What is the file size limit for image to PDF conversion?',
            'answer': 'You can upload images up to 10 MB each for PDF conversion. This supports high-resolution photos and professional images. For larger files, we recommend compressing your images first or using our batch conversion feature for multiple smaller files.'
        },
        {
            'question': 'Do I need to install software or create an account?',
            'answer': 'No installation or registration required! Our image to PDF converter works entirely in your web browser. Simply visit our website, upload your images, and convert to PDF instantly. Works on Windows, Mac, Linux, iOS, and Android devices.'
        }
    ],
    'tr': [
        {
            'question': 'JPG, PNG, HEIC resimlerini ücretsiz PDF\'ye nasıl çeviririm?',
            'answer': 'Resim PDF dönüştürme çok basit: 1) Sürükle-bırak arayüzümüzle JPG, PNG, HEIC, WEBP, BMP veya TIFF dosyalarınızı seçin 2) Tekli veya toplu dönüştürme modunu seçin 3) Dönüştür\'e tıklayın ve PDF\'nizi anında indirin. Kayıt gerekmez, tamamen ücretsiz ve filigran yok.'
        },
        {
            'question': 'Bu resim PDF dönüştürücü güvenli mi?',
            'answer': 'Evet, online resim PDF dönüştürücümüz dosyalarınızı korumak için 256-bit SSL şifreleme kullanır. Yüklenen tüm resimler 1 saat içinde sunucularımızdan otomatik silinir. Dosyalarınızı asla saklamaz, paylaşmaz veya erişmeyiz. Gizliliğiniz ve veri güvenliğiniz önceliğimizdir.'
        },
        {
            'question': 'Hangi resim formatlarını PDF\'ye çevirebilirim?',
            'answer': 'Dönüştürücümüz tüm popüler resim formatlarını destekler: JPG/JPEG, PNG, HEIC (iPhone fotoğrafları), WEBP, BMP, TIFF. Tek resim veya toplu dönüştürme ile birden fazla resmi PDF\'ye çevirebilirsiniz. Tüm formatlar PDF çıktısında orijinal kalitelerini korur.'
        },
        {
            'question': 'Birden fazla resmi aynı anda PDF\'ye çevirebilir miyim?',
            'answer': 'Evet! Toplu resim PDF dönüştürücümüz aynı anda 20\'ye kadar resim seçip dönüştürmenize izin verir. "Toplu Mod"a geçin, birden fazla dosya seçin ve tüm resimlerinizle tek PDF veya zip halinde ayrı PDF\'ler alın.'
        },
        {
            'question': 'Resim PDF dönüştürme için dosya boyutu sınırı nedir?',
            'answer': 'PDF dönüştürme için her resim 10 MB\'a kadar olabilir. Bu yüksek çözünürlüklü fotoğrafları ve profesyonel resimleri destekler. Daha büyük dosyalar için önce resimlerinizi sıkıştırmanızı veya toplu dönüştürme özelliğimizi kullanmanızı öneriyoruz.'
        },
        {
            'question': 'Yazılım yüklemem veya hesap oluşturmam gerekiyor mu?',
            'answer': 'Kurulum veya kayıt gerekmez! Resim PDF dönüştürücümüz tamamen web tarayıcınızda çalışır. Web sitemizi ziyaret edin, resimlerinizi yükleyin ve anında PDF\'ye çevirin. Windows, Mac, Linux, iOS ve Android cihazlarda çalışır.'
        }
    ],
    'es': [
        {
            'question': '¿Qué es la conversión de Imagen a PDF y por qué es necesaria?',
            'answer': 'La conversión de Imagen a PDF es el proceso de convertir varios formatos de archivo de imagen (como JPG, PNG, HEIC, etc.) en un documento PDF. Esto es útil para combinar múltiples imágenes en un solo archivo, preservar el diseño del documento o compartir imágenes en un formato universalmente accesible.'
        },
        {
            'question': '¿Es seguro el convertidor en línea de Imagen a PDF?',
            'answer': 'Sí, nuestro convertidor de Imagen a PDF es completamente seguro. Sus archivos cargados están protegidos con cifrado SSL y se eliminan automáticamente de nuestros servidores después del procesamiento. No se almacenan archivos ni se comparten con terceros. Su privacidad es nuestra prioridad.'
        },
        {
            'question': '¿Cuánto tiempo tarda la conversión de Imagen a PDF?',
            'answer': 'La conversión de Imagen a PDF generalmente toma entre 1-5 segundos por archivo. El tiempo de procesamiento puede variar según el tamaño del archivo y la velocidad de su internet. Gracias a nuestros servidores rápidos, incluso los archivos grandes se procesan rápidamente.'
        },
        {
            'question': '¿Cuáles son las ventajas del formato PDF para imágenes?',
            'answer': 'Las principales ventajas del formato PDF para imágenes incluyen: la capacidad de combinar múltiples imágenes en un solo documento, la preservación del diseño y la calidad, la accesibilidad universal en todos los dispositivos y sistemas operativos, y a menudo tamaños de archivo más pequeños en comparación con los formatos de imagen sin comprimir.'
        },
        {
            'question': '¿Cuál es el tamaño máximo de archivo que puedo cargar?',
            'answer': 'Con nuestro convertidor de Imagen a PDF, puede cargar archivos de hasta 10 MB de una vez (esta límite puede ser ajustado en la configuración del administrador). Esta tamaño es suficiente para la mayoría de los archivos de imagen. Para archivos más grandes, es posible que deba comprimirlos primero o utilizar una conversión por lotes para varios archivos más pequeños.'
        }
    ],
    'de': [
        {
            'question': 'Was ist die Konvertierung von Bildern in PDF und warum wird sie benötigt?',
            'answer': 'Die Konvertierung von Bildern in PDF ist der Prozess der Umwandlung verschiedener Bilddateiformate (wie JPG, PNG, HEIC usw.) in ein PDF-Dokument. Dies ist nützlich, um mehrere Bilder in einer einzigen Datei zu kombinieren, das Layout des Dokuments zu erhalten oder Bilder in einem universell zugänglichen Format zu teilen.'
        },
        {
            'question': 'Ist der Online-Konverter von Bildern in PDF sicher?',
            'answer': 'Ja, unser Konverter von Bildern in PDF ist absolut sicher. Ihre hochgeladenen Dateien sind mit SSL-Verschlüsselung geschützt und werden nach der Verarbeitung automatisch von unseren Servern gelöscht. Keine Dateien werden gespeichert oder an Dritte weitergegeben. Ihre Privatsphäre ist unsere Priorität.'
        },
        {
            'question': 'Wie lange dauert die Konvertierung von Bildern in PDF?',
            'answer': 'Die Konvertierung von Bildern in PDF dauert normalerweise zwischen 1-5 Sekunden pro Datei. Die Verarbeitungszeit kann je nach Dateigröße und Ihrer Internetgeschwindigkeit variieren. Dank unserer schnellen Server werden selbst große Dateien schnell verarbeitet.'
        },
        {
            'question': 'Was sind die Vorteile des PDF-Formats für Bilder?',
            'answer': 'Die Hauptvorteile des PDF-Formats für Bilder sind: die Möglichkeit, mehrere Bilder in einem einzigen Dokument zu kombinieren, die Beibehaltung von Layout und Qualität, universelle Zugänglichkeit über Geräte und Betriebssysteme hinweg und oft kleinere Dateigrößen im Vergleich zu unkomprimierten Bildformaten.'
        },
        {
            'question': 'Wie groß darf die Datei sein, die ich hochladen kann?',
            'answer': 'Mit unserem Konverter von Bildern in PDF können Sie Dateien bis zu 10 MB auf einmal hochladen (dieses Limit kann in den Admin-Einstellungen angepasst werden). Diese Größe ist für die meisten Bilddateien ausreichend. Für größere Dateien müssen Sie sie möglicherweise zuerst komprimieren oder eine Stapelkonvertierung für mehrere kleinere Dateien verwenden.'
        }
    ],
    'fr': [
        {
            'question': 'Qu\'est-ce que la conversion d\'Image en PDF et pourquoi est-elle nécessaire?',
            'answer': 'La conversion d\'Image en PDF est le processus de conversion de divers formats de fichiers image (tels que JPG, PNG, HEIC, etc.) en un document PDF. Ceci est utile pour combiner plusieurs images en un seul fichier, préserver la mise en page du document ou partager des images dans un format universellement accessible.'
        },
        {
            'question': 'Le convertisseur en ligne d\'Image en PDF est-il sûr?',
            'answer': 'Oui, notre convertisseur d\'Image en PDF est entièrement sûr. Vos fichiers téléchargés sont protégés par un cryptage SSL et automatiquement supprimés de nos serveurs après conversion. Aucun fichier n\'est stocké ou partagé avec des tiers. Votre confidentialité est notre priorité.'
        },
        {
            'question': 'Combien de temps prend la conversion d\'Image en PDF?',
            'answer': 'La conversion d\'Image en PDF prend généralement entre 1 et 5 secondes par fichier. Le temps de traitement peut varier en fonction de la taille du fichier et de votre vitesse Internet. Grâce à nos serveurs rapides, même les gros fichiers sont traités rapidement.'
        },
        {
            'question': 'Quels sont les avantages du format PDF pour les images?',
            'answer': 'Les principaux avantages du format PDF pour les images incluent: la possibilité de combiner plusieurs images en un seul document, la préservation de la mise en page et de la qualité, l\'accessibilité universelle sur tous les appareils et systèmes d\'exploitation, et souvent des tailles de fichier plus petites par rapport aux formats d\'image non compressés.'
        },
        {
            'question': 'Quelle est la taille maximale de fichier que je peux télécharger?',
            'answer': 'Avec notre convertisseur d\'Image en PDF, vous pouvez télécharger des fichiers jusqu\'à 10 MB à la fois (cette limite peut être ajustée dans les paramètres d\'administration). Cette taille est suffisante pour la plupart des fichiers image. Pour des fichiers plus volumineux, vous devrez peut-être les compresser d\'abord ou utiliser une conversion par lots pour plusieurs fichiers plus petits.'
        }
    ],
    'ar': [
        {
            'question': 'ما هو تحويل الصورة إلى PDF ولماذا هو مطلوب؟',
            'answer': 'تحويل الصورة إلى PDF هو عملية تحويل تنسيقات ملفات الصور المختلفة (مثل JPG، PNG، HEIC، إلخ) إلى مستند PDF. هذا مفيد لدمج صور متعددة في ملف واحد، والحفاظ على تخطيط المستند، أو مشاركة الصور بتنسيق يمكن الوصول إليه عالميًا.'
        },
        {
            'question': 'هل محول الصور إلى PDF عبر الإنترنت آمن؟',
            'answer': 'نعم، محول الصور إلى PDF الخاص بنا آمن تمامًا. ملفاتك المرفوعة محمية بتشفير SSL ويتم حذفها تلقائيًا من خوادمنا بعد المعالجة. لا يتم تخزين ملفات أو مشاركتها مع أطراف ثالثة. خصوصيتك هي أولويتنا.'
        },
        {
            'question': 'كم من الوقت يستغرق تحويل الصور إلى PDF؟',
            'answer': 'يستغرق تحويل الصور إلى PDF عادةً ما بين 1-5 ثوانٍ لكل ملف. قد يختلف وقت المعالجة حسب حجم الملف وسرعة الإنترنت لديك. بفضل خوادمنا السريعة، تتم معالجة الملفات الكبيرة بسرعة.'
        },
        {
            'question': 'ما هي مزايا تنسيق PDF للصور؟',
            'answer': 'تشمل المزايا الرئيسية لتنسيق PDF للصور: القدرة على دمج صور متعددة في مستند واحد، والحفاظ على التخطيط والجودة، وإمكانية الوصول العالمية عبر الأجهزة وأنظمة التشغيل، وغالبًا ما تكون أحجام الملفات أصغر مقارنة بتنسيقات الصور غير المضغوطة.'
        },
        {
            'question': 'ما هو الحد الأقصى لحجم الملف الذي يمكنني رفعه؟',
            'answer': 'مع محول الصور إلى PDF الخاص بنا، يمكنك تحميل ملفات تصل إلى 10 ميجابايت في المرة الواحدة (يمكن تعديل هذا الحد في إعدادات المسؤول). هذا الحجم كافٍ لمعظم ملفات الصور. للملفات الأكبر، قد تحتاج إلى ضغطها أولاً أو استخدام تحويل مجمع لملفات أصغر متعددة.'
        }
    ],
    'ru': [
        {
            'question': 'Что такое конвертация изображений в PDF и зачем она нужна?',
            'answer': 'Конвертация изображений в PDF — это процесс преобразования различных форматов файлов изображений (таких как JPG, PNG, HEIC и т. д.) в документ PDF. Это полезно для объединения нескольких изображений в один файл, сохранения макета документа или обмена изображениями в универсально доступном формате.'
        },
        {
            'question': 'Безопасен ли онлайн-конвертер изображений в PDF?',
            'answer': 'Да, наш конвертер изображений в PDF абсолютно безопасен. Ваши загруженные файлы защищены SSL-шифрованием и автоматически удаляются с наших серверов после обработки. Файлы не хранятся и не передаются третьим лицам. Ваша конфиденциальность — наш приоритет.'
        },
        {
            'question': 'Сколько времени занимает конвертация изображений в PDF?',
            'answer': 'Конвертация изображений в PDF обычно занимает от 1 до 5 секунд на файл. Время обработки может варьироваться в зависимости от размера файла и скорости вашего интернета. Благодаря нашим быстрым серверам даже большие файлы обрабатываются быстро.'
        },
        {
            'question': 'Каковы преимущества формата PDF для изображений?',
            'answer': 'Основные преимущества формата PDF для изображений включают: возможность объединения нескольких изображений в один документ, сохранение макета и качества, универсальную доступность на всех устройствах и операционных системах, а также часто меньшие размеры файлов по сравнению с несжатыми форматами изображений.'
        },
        {
            'question': 'Какой максимальный размер файла я могу загрузить?',
            'answer': 'С нашим конвертером изображений в PDF вы можете загружать файлы размером до 10 МБ за раз (этот предел можно изменить в настройках администратора). Этот размер достаточен для большинства файлов изображений. Для файлов большего размера вам может потребоваться сначала сжать их или использовать пакетную конвертацию для нескольких меньших файлов.'
        }
    ],
    'zh': [
        {
            'question': '什么是图片转PDF转换，为什么需要它？',
            'answer': '图片转PDF转换是将各种图像文件格式（如JPG、PNG、HEIC等）转换为PDF文档的过程。这对于将多个图像合并到一个文件中、保留文档布局或以普遍可访问的格式共享图像非常有用。'
        },
        {
            'question': '在线图片转PDF转换器安全吗？',
            'answer': '是的，我们的图片转PDF转换器是完全安全的。您上传的文件受SSL加密保护，并在处理后自动从我们的服务器中删除。不会存储文件或与第三方共享。您的隐私是我们的优先考虑。'
        },
        {
            'question': '图片转PDF转换需要多长时间？',
            'answer': '图片转PDF转换通常需要每文件1-5秒。处理时间可能因文件大小和您的网络速度而异。由于我们拥有快速的服务器，即使是大文件也能快速处理。'
        },
        {
            'question': 'PDF格式对于图像有哪些优势？',
            'answer': 'PDF格式对于图像的主要优势包括：能够将多个图像合并到一个文档中、保留布局和质量、跨设备和操作系统普遍可访问性，以及通常比未压缩的图像格式具有更小的文件大小。'
        },
        {
            'question': '我可以上传的最大文件大小是多少？',
            'answer': '使用我们的图片转PDF转换器，一次最多可以上传10 MB的文件（此限制可在管理员设置中调整）。此大小对于大多数图像文件来说已足够。对于较大的文件，您可能需要先压缩它们，或为多个较小的文件使用批量转换。'
        }
    ],
    'hi': [
        {
            'question': 'Image to PDF conversion क्या है और इसकी आवश्यकता क्यों है?',
            'answer': 'Image to PDF conversion विभिन्न छवि फ़ाइल स्वरूपों (जैसे JPG, PNG, HEIC, आदि) को PDF दस्तावेज़ में बदलने की प्रक्रिया है। यह कई छवियों को एक फ़ाइल में संयोजित करने, दस्तावेज़ लेआउट को बनाए रखने, या सार्वभौमिक रूप से सुलभ प्रारूप में छवियों को साझा करने के लिए उपयोगी है।'
        },
        {
            'question': 'क्या ऑनलाइन Image to PDF कनवर्टर सुरक्षित है?',
            'answer': 'हाँ, हमारा Image to PDF कनवर्टर पूरी तरह से सुरक्षित है। आपकी अपलोड की गई फ़ाइलें SSL एन्क्रिप्शन से सुरक्षित हैं और प्रसंस्करण के बाद हमारे सर्वर से स्वचालित रूप से हटा दी जाती हैं। कोई फ़ाइलें संग्रहीत नहीं की जाती हैं या तीसरे पक्ष के साथ साझा नहीं की जाती हैं। आपकी गोपनीयता हमारी प्राथमिकता है।'
        },
        {
            'question': 'Image to PDF conversion में कितना समय लगता है?',
            'answer': 'Image to PDF conversion में आमतौर पर प्रति फ़ाइल 1-5 सेकंड लगते हैं। प्रसंस्करण का समय फ़ाइल के आकार और आपकी इंटरनेट की गति के आधार पर भिन्न हो सकता है। हमारे तेज़ सर्वर की बदौलत, बड़ी फ़ाइलें भी जल्दी प्रोसेस हो जाती हैं।'
        },
        {
            'question': 'छवियों के लिए PDF प्रारूप के क्या लाभ हैं?',
            'answer': 'छवियों के लिए PDF प्रारूप के मुख्य लाभों में शामिल हैं: कई छवियों को एक दस्तावेज़ में संयोजित करने की क्षमता, लेआउट और गुणवत्ता का संरक्षण, सभी उपकरणों और ऑपरेटिंग सिस्टम पर सार्वभौमिक पहुंच, और अक्सर बिना संपीड़ित छवि प्रारूपों की तुलना में छोटे फ़ाइल आकार।'
        },
        {
            'question': 'मैं अधिकतम कितना फ़ाइल आकार अपलोड कर सकता हूं?',
            'answer': 'हमारे Image to PDF कनवर्टर के साथ, आप एक बार में 10 MB तक की फ़ाइलें अपलोड कर सकते हैं (यह सीमा व्यवस्थापक सेटिंग्स में समायोजित की जा सकती है)। यह आकार अधिकांश छवि फ़ाइलों के लिए पर्याप्त है। बड़ी फ़ाइलों के लिए, आपको उन्हें पहले संपीड़ित करने या कई छोटी फ़ाइलों के लिए बैच रूपांतरण का उपयोग करने की आवश्यकता हो सकती है।'
        }
    ]
}

# PNG to JPG specific FAQ data (kept for context if needed elsewhere)
PNG_TO_JPG_FAQ_DATA = {
    'en': [
        {
            'question': 'What is PNG to JPG conversion and when should I use it?',
            'answer': 'PNG to JPG conversion transforms PNG format images to JPEG format. This is useful when you need smaller file sizes for web uploads, email attachments, or storage optimization. JPG files are significantly smaller than PNG but use lossy compression.'
        },
        {
            'question': 'Will I lose image quality when converting PNG to JPG?',
            'answer': 'JPG uses lossy compression, so there will be some quality reduction. However, our converter optimizes the quality to 85% which provides an excellent balance between file size and visual quality. For most uses, the difference is barely noticeable.'
        },
        {
            'question': 'What happens to transparency when converting PNG to JPG?',
            'answer': 'JPG format does not support transparency. When converting PNG files with transparent backgrounds, our converter automatically replaces transparent areas with a white background to ensure the image displays correctly.'
        },
        {
            'question': 'How much smaller will my file be after PNG to JPG conversion?',
            'answer': 'Typically, JPG files are 50-80% smaller than equivalent PNG files. The exact reduction depends on image content - photos with many colors compress more than graphics with few colors. This makes JPG ideal for photographs and web images.'
        },
        {
            'question': 'Is PNG to JPG conversion suitable for all types of images?',
            'answer': 'PNG to JPG works best for photographs and images with many colors. For logos, graphics with text, or images requiring transparency, keeping the PNG format is recommended. JPG is perfect for reducing file sizes of photos and complex images.'
        }
    ],
    'tr': [
        {
            'question': 'PNG\'den JPG\'ye dönüştürme nedir ve ne zaman kullanmalıyım?',
            'answer': 'PNG\'den JPG\'ye dönüştürme, PNG formatındaki görüntüleri JPEG formatına çevirir. Bu, web yüklemeleri, e-posta ekleri veya depolama optimizasyonu için daha küçük dosya boyutlarına ihtiyaç duyduğunuzda faydalıdır. JPG dosyaları PNG\'den önemli ölçüde küçüktür ancak kayıplı sıkıştırma kullanır.'
        },
        {
            'question': 'PNG\'yi JPG\'ye dönüştürürken görüntü kalitesini kaybeder miyim?',
            'answer': 'JPG kayıplı sıkıştırma kullandığı için bir miktar kalite kaybı olacaktır. Ancak dönüştürücümüz %85 kalite optimizasyonu yaparak dosya boyutu ve görsel kalite arasında mükemmel bir denge sağlar. Çoğu kullanım için fark zar zor fark edilir.'
        },
        {
            'question': 'PNG\'yi JPG\'ye dönüştürürken şeffaflığa ne olur?',
            'answer': 'JPG formatı şeffaflığı desteklemez. Şeffaf arka planı olan PNG dosyalarını dönüştürürken, dönüştürücümüz şeffaf alanları otomatik olarak beyaz arka planla değiştirerek görüntünün doğru görüntülenmesini sağlar.'
        },
        {
            'question': 'PNG\'den JPG\'ye dönüştürmeden sonra dosyam ne kadar küçülür?',
            'answer': 'Genellikle JPG dosyaları eşdeğer PNG dosyalarından %50-80 daha küçüktür. Kesin azalma görüntü içeriğine bağlıdır - çok renkli fotoğraflar az renkli grafiklerden daha fazla sıkışır. Bu JPG\'yi fotoğraflar ve web görüntüleri için ideal kılar.'
        },
        {
            'question': 'PNG\'den JPG\'ye dönüştürme tüm görüntü türleri için uygun mudur?',
            'answer': 'PNG\'den JPG\'ye dönüştürme fotoğraflar ve çok renkli görüntüler için en iyi sonucu verir. Logolar, metin içeren grafikler veya şeffaflık gerektiren görüntüler için PNG formatını korumak önerilir. JPG, fotoğrafların ve karmaşık görüntülerin dosya boyutlarını küçültmek için mükemmeldir.'
        }
    ],
    'es': [
        {
            'question': '¿Qué es la conversión de PNG a JPG y cuándo debo usarla?',
            'answer': 'La conversión de PNG a JPG transforma imágenes en formato PNG a formato JPEG. Esto es útil cuando necesitas tamaños de archivo más pequeños para cargas web, archivos adjuntos de correo o optimización de almacenamiento. Los archivos JPG son significativamente más pequeños que PNG pero usan compresión con pérdida.'
        },
        {
            'question': '¿Perderé calidad de imagen al convertir PNG a JPG?',
            'answer': 'JPG usa compresión con pérdida, por lo que habrá alguna reducción de calidad. Sin embargo, nuestro convertidor optimiza la calidad al 85% lo que proporciona un excelente equilibrio entre tamaño de archivo y calidad visual. Para la mayoría de usos, la diferencia es apenas perceptible.'
        },
        {
            'question': '¿Qué pasa con la transparencia al convertir PNG a JPG?',
            'answer': 'El formato JPG no admite transparencia. Al convertir archivos PNG con fondos transparentes, nuestro convertidor reemplaza automáticamente las áreas transparentes con un fondo blanco para asegurar que la imagen se muestre correctamente.'
        },
        {
            'question': '¿Cuánto más pequeño será mi archivo después de la conversión PNG a JPG?',
            'answer': 'Típicamente, los archivos JPG son 50-80% más pequeños que archivos PNG equivalentes. La reducción exacta depende del contenido de la imagen - las fotos con muchos colores se comprimen más que los gráficos con pocos colores. Esto hace que JPG sea ideal para fotografías e imágenes web.'
        },
        {
            'question': '¿Es la conversión PNG a JPG adecuada para todos los tipos de imágenes?',
            'answer': 'PNG a JPG funciona mejor para fotografías e imágenes con muchos colores. Para logos, gráficos con texto, o imágenes que requieren transparencia, se recomienda mantener el formato PNG. JPG es perfecto para reducir tamaños de archivo de fotos e imágenes complejas.'
        }
    ],
    'de': [
        {
            'question': 'Was ist PNG zu JPG Konvertierung und wann sollte ich sie verwenden?',
            'answer': 'PNG zu JPG Konvertierung wandelt PNG-Format Bilder in JPEG-Format um. Dies ist nützlich, wenn Sie kleinere Dateigrößen für Web-Uploads, E-Mail-Anhänge oder Speicher-Optimierung benötigen. JPG-Dateien sind deutlich kleiner als PNG, verwenden aber verlustbehaftete Kompression.'
        },
        {
            'question': 'Verliere ich Bildqualität beim Konvertieren von PNG zu JPG?',
            'answer': 'JPG verwendet verlustbehaftete Kompression, daher wird es eine gewisse Qualitätsreduzierung geben. Unser Konverter optimiert jedoch die Qualität auf 85%, was eine ausgezeichnete Balance zwischen Dateigröße und visueller Qualität bietet. Für die meisten Anwendungen ist der Unterschied kaum wahrnehmbar.'
        },
        {
            'question': 'Was passiert mit der Transparenz beim Konvertieren von PNG zu JPG?',
            'answer': 'JPG-Format unterstützt keine Transparenz. Beim Konvertieren von PNG-Dateien mit transparentem Hintergrund ersetzt unser Konverter automatisch transparente Bereiche mit einem weißen Hintergrund, um sicherzustellen, dass das Bild korrekt angezeigt wird.'
        },
        {
            'question': 'Wie viel kleiner wird meine Datei nach der PNG zu JPG Konvertierung?',
            'answer': 'Typischerweise sind JPG-Dateien 50-80% kleiner als entsprechende PNG-Dateien. Die genaue Reduzierung hängt vom Bildinhalt ab - Fotos mit vielen Farben komprimieren mehr als Grafiken mit wenigen Farben. Dies macht JPG ideal für Fotografien und Web-Bilder.'
        },
        {
            'question': 'Ist PNG zu JPG Konvertierung für alle Bildtypen geeignet?',
            'answer': 'PNG zu JPG funktioniert am besten für Fotografien und Bilder mit vielen Farben. Für Logos, Grafiken mit Text oder Bilder, die Transparenz erfordern, wird empfohlen, das PNG-Format beizubehalten. JPG ist perfekt zum Reduzieren von Dateigrößen von Fotos und komplexen Bildern.'
        }
    ],
    'fr': [
        {
            'question': 'Qu\'est-ce que la conversion PNG vers JPG et quand dois-je l\'utiliser?',
            'answer': 'La conversion PNG vers JPG transforms images au format PNG vers le format JPEG. C\'est utile lorsque vous avez besoin de tailles de fichier plus petites pour les téléchargements web, les pièces jointes d\'email ou l\'optimisation de stockage. Les fichiers JPG sont significativement plus petits que PNG mais utilisent une compression avec perte.'
        },
        {
            'question': 'Vais-je perdre la qualité d\'image en convertissant PNG vers JPG?',
            'answer': 'JPG utilise une compression avec perte, il y aura donc une certaine réduction de qualité. Cependant, notre convertisseur optimise la qualité à 85% ce qui fournit un excellent équilibre entre taille de fichier et qualité visuelle. Pour la plupart des utilisations, la différence est à peine perceptible.'
        },
        {
            'question': 'Que se passe-t-il avec la transparence lors de la conversion PNG vers JPG?',
            'answer': 'Le format JPG ne supporte pas la transparence. Lors de la conversion de fichiers PNG avec des arrière-plans transparents, notre convertisseur remplace automatiquement les zones transparentes par un arrière-plan blanc pour s\'assurer que l\'image s\'affiche correctement.'
        },
        {
            'question': 'De combien mon fichier sera-t-il plus petit après la conversion PNG vers JPG?',
            'answer': 'Typiquement, les fichiers JPG sont 50-80% plus petits que les fichiers PNG équivalents. La réduction exacte dépend du contenu de l\'image - les photos avec beaucoup de couleurs se compressent plus que les graphiques avec peu de couleurs. Cela rend JPG idéal pour les photographies et les images web.'
        },
        {
            'question': 'La conversion PNG vers JPG convient-elle à tous les types d\'images?',
            'answer': 'PNG vers JPG fonctionne mieux pour les photographies et les images avec beaucoup de couleurs. Pour les logos, les graphiques avec du texte, ou les images nécessitant la transparence, il est recommandé de garder le format PNG. JPG est parfait pour réduire les tailles de fichier des photos et images complexes.'
        }
    ],
    'ar': [
        {
            'question': 'ما هو تحويل PNG إلى JPG ومتى يجب أن أستخدمه؟',
            'answer': 'تحويل PNG إلى JPG يحول الصور بتنسيق PNG إلى تنسيق JPEG. هذا مفيد عندما تحتاج إلى أحجام ملفات أصغر للتحميل على الويب أو مرفقات البريد الإلكتروني أو تحسين التخزين. ملفات JPG أصغر بكثير من PNG لكنها تستخدم ضغطًا مع فقدان.'
        },
        {
            'question': 'هل سأفقد جودة الصورة عند تحويل PNG إلى JPG؟',
            'answer': 'JPG يستخدم ضغطًا مع فقدان، لذا سيكون هناك بعض تقليل الجودة. ومع ذلك، يحسن محولنا الجودة إلى 85% مما يوفر توازنًا ممتازًا بين حجم الملف والجودة البصرية. لمعظم الاستخدامات، الفرق بالكاد يُلاحظ.'
        },
        {
            'question': 'ماذا يحدث للشفافية عند تحويل PNG إلى JPG؟',
            'answer': 'تنسيق JPG لا يدعم الشفافية. عند تحويل ملفات PNG ذات خلفيات شفافة، يستبدل محولنا تلقائيًا المناطق الشفافة بخلفية بيضاء لضمان عرض الصورة بشكل صحيح.'
        },
        {
            'question': 'كم سيكون ملفي أصغر بعد تحويل PNG إلى JPG؟',
            'answer': 'عادة، ملفات JPG أصغر بنسبة 50-80% من ملفات PNG المكافئة. التقليل الدقيق يعتمد على محتوى الصورة - الصور ذات الألوان الكثيرة تنضغط أكثر من الرسوم البيانية ذات الألوان القليلة. هذا يجعل JPG مثاليًا للصور الفوتوغرافية وصور الويب.'
        },
        {
            'question': 'هل تحويل PNG إلى JPG مناسب لجميع أنواع الصور؟',
            'answer': 'PNG إلى JPG يعمل بشكل أفضل للصور الفوتوغرافية والصور ذات الألوان الكثيرة. للشعارات والرسوم البيانية مع النصوص أو الصور التي تتطلب شفافية، يُنصح بالاحتفاظ بتنسيق PNG. JPG مثالي لتقليل أحجام ملفات الصور والصور المعقدة.'
        }
    ],
    'ru': [
        {
            'question': 'Что такое конвертация PNG в JPG и когда мне следует её использовать?',
            'answer': 'Конвертация PNG в JPG преобразует изображения формата PNG в формат JPEG. Это полезно, когда вам нужны меньшие размеры файлов для веб-загрузок, вложений электронной почты или оптимизации хранения. Файлы JPG значительно меньше PNG, но используют сжатие с потерями.'
        },
        {
            'question': 'Потеряю ли я качество изображения при конвертации PNG в JPG?',
            'answer': 'JPG использует сжатие с потерями, поэтому будет некоторое снижение качества. Однако наш конвертер оптимизирует качество до 85%, что обеспечивает отличный баланс между размером файла и визуальным качеством. Для большинства применений разница едва заметна.'
        },
        {
            'question': 'Что происходит с прозрачностью при конвертации PNG в JPG?',
            'answer': 'Формат JPG не поддерживает прозрачность. При конвертации PNG файлов с прозрачным фоном наш конвертер автоматически заменяет прозрачные области белым фоном для обеспечения корректного отображения изображения.'
        },
        {
            'question': 'Насколько меньше будет мой файл после конвертации PNG в JPG?',
            'answer': 'Обычно файлы JPG на 50-80% меньше эквивалентных файлов PNG. Точное уменьшение зависит от содержимого изображения - фотографии с множеством цветов сжимаются больше чем графика с небольшим количеством цветов. Это делает JPG идеальным для фотографий и веб-изображений.'
        },
        {
            'question': 'Подходит ли конвертация PNG в JPG для всех типов изображений?',
            'answer': 'PNG в JPG работает лучше всего для фотографий и изображений с множеством цветов. Для логотипов, графики с текстом или изображений, требующих прозрачности, рекомендуется сохранить формат PNG. JPG идеален для уменьшения размеров файлов фотографий и сложных изображений.'
        }
    ],
    'zh': [
        {
            'question': '什么是PNG转JPG转换，我什么时候应该使用它？',
            'answer': 'PNG转JPG转换将PNG格式图像转换为JPEG格式。当您需要较小的文件大小用于网络上传、电子邮件附件或存储优化时，这很有用。JPG文件比PNG显著更小，但使用有损压缩。'
        },
        {
            'question': '将PNG转换为JPG时会丢失图像质量吗？',
            'answer': 'JPG使用有损压缩，因此会有一些质量降低。但是，我们的转换器将质量优化到85%，在文件大小和视觉质量之间提供了出色的平衡。对于大多数用途，差异几乎不可察觉。'
        },
        {
            'question': '将PNG转换为JPG时透明度会怎么样？',
            'answer': 'JPG格式不支持透明度。在转换具有透明背景的PNG文件时，我们的转换器会自动用白色背景替换透明区域，以确保图像正确显示。'
        },
        {
            'question': 'PNG转JPG转换后我的文件会小多少？',
            'answer': '通常，JPG文件比等效的PNG文件小50-80%。确切的减少取决于图像内容 - 具有许多颜色的照片比具有少数颜色的图形压缩更多。这使JPG成为照片和网络图像的理想选择。'
        },
        {
            'question': 'PNG转JPG转换适合所有类型的图像吗？',
            'answer': 'PNG转JPG对照片和具有许多颜色的图像效果最佳。对于徽标、带文本的图形或需要透明度的图像，建议保持PNG格式。JPG非常适合减少照片和复杂图像的文件大小。'
        }
    ],
    'hi': [
        {
            'question': 'PNG se JPG conversion kya hai aur mujhe iska upyog kab karna chahiye?',
            'answer': 'PNG se JPG conversion PNG format ki chhaviyon ko JPEG format mein badalta hai. Yah tab upyogi hai jab aapko web upload, email attachment ya storage optimization ke liye chhote file size ki avashyakta hoti hai. JPG files PNG se kafi chhoti hoti hain lekin lossy compression ka upyog karti hain.'
        },
        {
            'question': 'Kya PNG ko JPG mein convert karte samay main image quality kho dunga?',
            'answer': 'JPG upyog lossy compression ka karta hai, isliye kuchh gunavatta mein kami hogi. Halanki, hamara converter 85% gunavatta ko anukoolit karta hai jo file size aur visual gunavatta ke beech ek utkrisht santulan pradan karta hai. Adhikansh upyog ke liye, antar mushkil se dhyan dene yogya hai.'
        },
        {
            'question': 'PNG ko JPG mein convert karte samay transparency ka kya hota hai?',
            'answer': 'JPG format transparency ka samarthan nahin karta hai. Transparent background wali PNG files ko convert karte samay, hamara converter swatah transparent kshetron ko safed background se badal deta hai taki chhavi sahi tarike se pradarshit ho.'
        },
        {
            'question': 'PNG se JPG conversion ke baad meri file kitni chhoti hogi?',
            'answer': 'Aamtaur par, JPG files samakaksh PNG files se 50-80% chhoti hoti hain. Sahi kami chhavi samagri par nirbhar karti hai - anek rangon wali tasviren kam rangon wale graphics se adhik sampidit hoti hain. Yah JPG ko tasviron aur web chhaviyon ke liye adarsh banata hai.'
        },
        {
            'question': 'Kya PNG se JPG conversion sabhi prakar ki chhaviyon ke liye upyukt hai?',
            'answer': 'PNG se JPG tasviron aur anek rangon wali chhaviyon ke liye sabse achha kaam karta hai. Logos, text wale graphics, ya transparency ki avashyakta wali chhaviyon ke liye, PNG format ko banaye rakhne ki sifarish ki jati hai. JPG tasviron aur jatil chhaviyon ke file size ko kam karne ke liye bilkul sahi hai.'
        }
    ]
}

app = Flask(__name__)
app.secret_key = 'dijita-gorsel-donusturucu-2025-secret-key'

# Paths
DATA_FOLDER = 'data'
UPLOAD_FOLDER = 'uploads'
CONVERTED_FOLDER = 'converted'
STATIC_FOLDER = 'static'
IMAGES_FOLDER = os.path.join(STATIC_FOLDER, 'images')
CONFIG_FILE = os.path.join(DATA_FOLDER, 'config.json')
STATS_FILE = os.path.join(DATA_FOLDER, 'stats.json')
ERROR_LOG_FILE = os.path.join(DATA_FOLDER, 'error_log.json')
VISITOR_LOG_FILE = os.path.join(DATA_FOLDER, 'visitor_log.json')
USERS_FILE = os.path.join(DATA_FOLDER, 'users.json')
SETTINGS_FILE = os.path.join(DATA_FOLDER, 'settings.json')

# Create directories
for folder in [DATA_FOLDER, UPLOAD_FOLDER, CONVERTED_FOLDER, STATIC_FOLDER, IMAGES_FOLDER]:
    os.makedirs(folder, exist_ok=True)

ALLOWED_EXTENSIONS_JPG_TO_PNG = {'jpg', 'jpeg'}
ALLOWED_EXTENSIONS_PNG_TO_JPG = {'png'}
ALLOWED_EXTENSIONS_IMAGE_TO_PDF = {'jpg', 'jpeg', 'png', 'heic', 'heif', 'webp', 'bmp', 'tiff'}

# Default configuration
DEFAULT_CONFIG = {
    "max_upload_size_mb": 200,
    "delete_after_minutes": 60,
    "ads_code": "",
    "success_message": "🎉 Dosyanız başarıyla PDF formatına dönüştürüldü! Artık indirebilirsiniz."
}

# Default stats
DEFAULT_STATS = {
    "total_conversions": 0,
    "total_data_mb": 0,
    "conversions": [],
    "last_updated": datetime.now().isoformat()
}

# Default users
DEFAULT_USERS = {
    "users": [
        {
            "id": 1,
            "username": "Dijita",
            "password": "Dijita1234@@",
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
    "seo_title": "Image to PDF Converter - Free Online Tool",
    "seo_description": "Convert your JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF files to PDF format quickly and securely. Completely free with no quality loss.",
    "google_analytics_id": "",
    "google_search_console_id": "",
    "enable_hreflang": True,
    "language_meta_descriptions": {
        "en": "Convert JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF images to PDF online free. Fast, secure image-to-PDF conversion with no file size limits. Batch convert multiple images to PDF instantly.",
        "tr": "JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF resimlerini ücretsiz PDF\'ye dönüştürün. Hızlı, güvenli resim-PDF çevirici, dosya boyutu sınırı yok. Toplu resim PDF dönüştürme işlemi.",
        "es": "Convierte imágenes JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF a PDF gratis online. Conversión rápida y segura de imagen-a-PDF sin límites. Convierte múltiples imágenes a PDF por lotes.",
        "de": "JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF Bilder kostenlos online zu PDF konvertieren. Schnelle, sichere Bild-zu-PDF Konvertierung ohne Größenlimits. Batch-Konvertierung mehrerer Bilder zu PDF.",
        "fr": "Convertissez images JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF en PDF gratuit en ligne. Conversion rapide et sécurisée image-vers-PDF sans limites. Convertissez plusieurs images en PDF par lots.",
        "ar": "حول صور JPG، JPEG، PNG، HEIC، WEBP، BMP، TIFF إلى PDF مجاناً أونلاين. تحويل سريع وآمن من صورة-إلى-PDF بدون حدود حجم. تحويل مجموعي لعدة صور إلى PDF فوراً.",
        "ru": "Конвертируйте изображения JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF в PDF бесплатно онлайн. Быстрое, безопасное преобразование изображение-в-PDF без ограничений. Пакетное преобразование нескольких изображений в PDF.",
        "zh": "免费在线将JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF图片转换为PDF。快速安全的图片转PDF转换，无文件大小限制。批量转换多张图片为PDF。",
        "hi": "JPG, JPEG, PNG, HEIC, WEBP, BMP, TIFF इमेज को मुफ्त में ऑनलाइन PDF में कन्वर्ट करें। तेज़, सुरक्षित इमेज-से-PDF कन्वर्जन बिना साइज़ लिमिट। एक साथ कई इमेज को PDF में बैच कन्वर्ट करें।"
    },
    "language_titles": {
        "en": "Free Image to PDF Converter Online - JPG PNG HEIC to PDF | No Sign-up Required",
        "tr": "Ücretsiz Resim PDF Dönüştürücü - JPG PNG HEIC PDF Çevirici | Kayıt Gerektirmez",
        "es": "Convertidor Gratuito de Imagen a PDF Online - JPG PNG HEIC a PDF | Sin Registro",
        "de": "Kostenloser Bild zu PDF Konverter Online - JPG PNG HEIC zu PDF | Ohne Anmeldung",
        "fr": "Convertisseur Gratuit Image en PDF En Ligne - JPG PNG HEIC vers PDF | Sans Inscription",
        "ar": "محول مجاني للصور إلى PDF أونلاين - JPG PNG HEIC إلى PDF | بدون تسجيل",
        "ru": "Бесплатный Конвертер Изображений в PDF Онлайн - JPG PNG HEIC в PDF | Без Регистрации",
        "zh": "免费在线图片转PDF转换器 - JPG PNG HEIC转PDF | 无需注册",
        "hi": "मुफ्त ऑनलाइन इमेज से PDF कन्वर्टर - JPG PNG HEIC से PDF | पंजीकरण की आवश्यकता नहीं"
    },
    "language_keywords": {
        "en": "image to pdf converter, jpg to pdf online, png to pdf free, heic to pdf converter, webp to pdf, batch image to pdf, convert images to pdf online, free pdf converter, image pdf merger, photo to pdf",
        "tr": "resim pdf dönüştürücü, jpg pdf çevirici, png pdf dönüştürme, heic pdf çevirici, webp pdf, toplu resim pdf, online resim pdf çevirici, ücretsiz pdf dönüştürücü, resim pdf birleştirme, fotoğraf pdf",
        "es": "convertidor imagen pdf, jpg a pdf online, png a pdf gratis, heic a pdf convertidor, webp a pdf, conversión lote imagen pdf, convertir imágenes pdf online, convertidor pdf gratuito, fusionar imagen pdf, foto a pdf",
        "de": "bild pdf konverter, jpg zu pdf online, png zu pdf kostenlos, heic zu pdf konverter, webp zu pdf, batch bild zu pdf, bilder zu pdf online konvertieren, kostenloser pdf konverter, bild pdf zusammenfügen, foto zu pdf",
        "fr": "convertisseur image pdf, jpg en pdf en ligne, png en pdf gratuit, heic en pdf convertisseur, webp en pdf, conversion lot image pdf, convertir images pdf en ligne, convertisseur pdf gratuit, fusionner image pdf, photo en pdf",
        "ar": "محول صورة pdf, jpg إلى pdf أونلاين, png إلى pdf مجاني, محول heic إلى pdf, webp إلى pdf, تحويل مجموعي صورة pdf, تحويل صور pdf أونلاين, محول pdf مجاني, دمج صورة pdf, صورة إلى pdf",
        "ru": "конвертер изображений pdf, jpg в pdf онлайн, png в pdf бесплатно, heic в pdf конвертер, webp в pdf, пакетное изображение в pdf, конвертировать изображения в pdf онлайн, бесплатный pdf конвертер, объединить изображение pdf, фото в pdf",
        "zh": "图片pdf转换器, jpg转pdf在线, png转pdf免费, heic转pdf转换器, webp转pdf, 批量图片转pdf, 在线图片转pdf, 免费pdf转换器, 图片pdf合并, 照片转pdf",
        "hi": "इमेज pdf कन्वर्टर, jpg से pdf ऑनलाइन, png से pdf फ्री, heic से pdf कन्वर्टर, webp से pdf, बैच इमेज से pdf, ऑनलाइन इमेज से pdf कन्वर्ट, फ्री pdf कन्वर्टर, इमेज pdf मर्ज, फोटो से pdf"
    },
    "structured_data_software": "",
    "structured_data_faq": "",
    "preload_fonts": "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap",
    "preload_css": "",
    "footer_text": "© 2025 Image to PDF Converter. All rights reserved. | Powered by Dijita",
    "favicon_url": "",
    "og_image_url": "",
    "og_image_width": "1200",
    "og_image_height": "630",
    "logo_url": "",
    "logo_desktop_width": "200",
    "logo_desktop_height": "50",
    "logo_mobile_width": "150",
    "logo_mobile_height": "40",
    "site_name": "Dijita Panel",
    "site_subtitle": "Gelişmiş Kontrol Merkezi",
    "admin_logo_url": "",
    "auto_robots": True,
    "robots_disallow": "/admin\n/login\n/logout\n/download/\n/uploads/\n/converted/",
    "robots_allow": "/",
    "robots_extra": "",
    "auto_sitemap": True,
    "homepage_priority": "1.0",
    "sitemap_changefreq": "daily",
    "sitemap_hreflang": True,
    "sitemap_extra_pages": ""
}

def hash_password(password):
    """Hash password with SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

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

def check_user_credentials(username, password):
    """Check if username/password combination is valid"""
    users_data = load_users()
    for user in users_data['users']:
        if user['username'] == username and user['password'] == password:
            # Update last login
            user['last_login'] = datetime.now().isoformat()
            save_users(users_data)
            return user
    return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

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
        'average_size_mb': round(average_size, 2),
        'last_5_conversions': last_5_conversions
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

def get_ip_logs():
    """Get recent IP logs for admin panel"""
    try:
        if not os.path.exists(VISITOR_LOG_FILE):
            return []

        with open(VISITOR_LOG_FILE, 'r', encoding='utf-8') as f:
            visitor_log = json.load(f)

        # Return last 50 visitors with formatted timestamps
        recent_visitors = sorted(visitor_log, key=lambda x: x['timestamp'], reverse=True)[:50]

        for visitor in recent_visitors:
            timestamp = datetime.fromisoformat(visitor['timestamp'])
            visitor['formatted_time'] = timestamp.strftime('%d.%m.%Y %H:%M:%S')

        return recent_visitors
    except Exception:
        return []

def get_user_by_id(user_id):
    """Get user by ID"""
    users_data = load_users()
    for user in users_data['users']:
        if user['id'] == user_id:
            return user
    return None

def update_user(user_id, username, password=None, role='admin'):
    """Update user information"""
    users_data = load_users()
    for user in users_data['users']:
        if user['id'] == user_id:
            user['username'] = username
            if password:
                user['password'] = password
            user['role'] = role
            save_users(users_data)
            return True
    return False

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
        # Return the specific meta description for PNG to JPG conversion
        return LANGUAGES.get(lang, LANGUAGES['en']).get('png_to_jpg_description', LANGUAGES['en']['description'])
    else:  # jpg_to_png or image_to_pdf
        return LANGUAGES.get(lang, LANGUAGES['en']).get('description', 'Image files to PDF format.')


def cleanup_old_files():
    """Clean up old converted files based on config (minute-based)"""
    config = load_config()
    delete_after_minutes = config.get('delete_after_minutes', 60)  # Default 1 hour in minutes
    cutoff_time = datetime.now() - timedelta(minutes=delete_after_minutes)

    for folder in [UPLOAD_FOLDER, CONVERTED_FOLDER]:
        if os.path.exists(folder):
            for filename in os.listdir(folder):
                file_path = os.path.join(folder, filename)
                if os.path.isfile(file_path):
                    try:
                        file_creation_time = datetime.fromtimestamp(os.path.getctime(file_path))
                        if file_creation_time < cutoff_time:
                            os.remove(file_path)
                    except OSError:
                        pass # Ignore errors during cleanup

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

def get_file_extension(filename):
    """Get file extension from filename"""
    if '.' in filename:
        return filename.rsplit('.', 1)[1].lower()
    return ''

def validate_file_upload(file, conversion_type='jpg_to_png', max_size_mb=10):
    """Validate file upload and return validation result with specific error messages"""
    result = {
        'valid': False,
        'error_type': None,
        'error_message': None,
        'file_size': 0
    }

    if not file or file.filename == '':
        result['error_type'] = 'no_file'
        result['error_message'] = get_text('please_select_file')
        return result

    # CRITICAL: Check file size FIRST before any other operations
    try:
        # Get current position
        current_pos = file.stream.tell()
        # Seek to end to get size
        file.stream.seek(0, 2)
        file_size = file.stream.tell()
        # Reset to original position
        file.stream.seek(current_pos)
        result['file_size'] = file_size

        # Use dynamic max size from admin settings
        max_size_bytes = max_size_mb * 1024 * 1024
        if file_size > max_size_bytes:
            result['error_type'] = 'file_too_large'
            result['error_message'] = f"{get_text('file_too_large')} {max_size_mb} {get_text('mb_per_file')}"
            return result

        # Also check for zero-size files
        if file_size == 0:
            result['error_type'] = 'empty_file'
            result['error_message'] = get_text('no_file_selected')
            return result

    except Exception as e:
        result['error_type'] = 'file_read_error'
        result['error_message'] = f'Unable to read file: {str(e)}'
        return result

    # Check file extension after size validation
    file_ext = get_file_extension(file.filename)
    if not file_ext:
        result['error_type'] = 'no_extension'
        result['error_message'] = 'File must have a valid extension'
        return result

    if conversion_type == 'jpg_to_png':
        allowed_exts = ALLOWED_EXTENSIONS_JPG_TO_PNG
        allowed_ext_str = 'JPG, JPEG'
    elif conversion_type == 'png_to_jpg':
        allowed_exts = ALLOWED_EXTENSIONS_PNG_TO_JPG
        allowed_ext_str = 'PNG'
    elif conversion_type == 'image_to_pdf':
        allowed_exts = ALLOWED_EXTENSIONS_IMAGE_TO_PDF
        allowed_ext_str = 'JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF'
    else:
        # Default or unsupported conversion type, allow common image types
        allowed_exts = ALLOWED_EXTENSIONS_JPG_TO_PNG | ALLOWED_EXTENSIONS_PNG_TO_JPG | {'heic', 'heif', 'webp', 'bmp', 'tiff'}
        allowed_ext_str = 'JPG, JPEG, PNG, HEIC, HEIF, WEBP, BMP, TIFF'


    if file_ext not in allowed_exts:
        result['error_type'] = 'invalid_extension'
        result['error_message'] = get_text('only_jpg_jpeg_accepted').replace('JPG and JPEG', allowed_ext_str)
        return result

    result['valid'] = True
    return result

def allowed_image_file(filename):
    """Check if file is an allowed image type for favicon/OG images"""
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'ico', 'svg'}
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

def save_uploaded_image(file, image_type):
    """Save uploaded image and return URL"""
    if file and allowed_image_file(file.filename):
        # Generate unique filename
        file_ext = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{image_type}_{uuid.uuid4().hex}.{file_ext}"
        file_path = os.path.join(IMAGES_FOLDER, unique_filename)

        # Save file
        file.save(file_path)

        # Return relative URL
        return f"/static/images/{unique_filename}"
    return None



@app.before_request
def before_request():
    """Clean up old files before each request"""
    cleanup_old_files()

@app.route('/api/translations')
def get_translations():
    """API endpoint to get all translations for client-side use"""
    return jsonify({
        'languages': LANGUAGES,
        'language_names': LANGUAGE_NAMES
    })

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
    meta_desc = settings.get('language_meta_descriptions', {}).get(lang) or get_meta_description(lang, 'image_to_pdf')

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
                         stats=get_stats_summary(),
                         lang=lang,
                         texts=LANGUAGES[lang],
                         faq_data=FAQ_DATA.get(lang, FAQ_DATA['en']),
                         language_names=LANGUAGE_NAMES,
                         all_languages=LANGUAGES,
                         meta_description=meta_desc,
                         hreflang_tags=hreflang_tags,
                         structured_data_software=structured_data_software,
                         structured_data_faq=structured_data_faq,
                         FAQ_DATA=FAQ_DATA)

@app.route('/upload', methods=['POST'])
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
    lang = session.get('language', 'en')
    texts = LANGUAGES.get(lang, LANGUAGES['en'])

    try:
        file = request.files.get('file')

        # Use dynamic max size from admin config
        max_size_mb = config.get('max_upload_size_mb', 10)

        # STRICT VALIDATION: Check file size and type BEFORE any processing
        validation_result = validate_file_upload(file, 'image_to_pdf', max_size_mb)

        if not validation_result['valid']:
            # Log the error with detailed information
            error_details = f"{validation_result['error_message']} (Size: {validation_result.get('file_size', 0) / (1024*1024):.1f} MB, Limit: {max_size_mb} MB)"
            log_error('upload_validation_failed', error_details, file.filename if file else None, ip_address)

            # Return immediately with user-friendly error on same page
            return render_template('index.html',
                                 config=config,
                                 settings=settings,
                                 lang=lang,
                                 texts=texts,
                                 language_names=LANGUAGE_NAMES,
                                 all_languages=LANGUAGES,
                                 faq_data=FAQ_DATA.get(lang, FAQ_DATA['en']),
                                 meta_description=get_meta_description(lang, 'image_to_pdf'),
                                 upload_error=validation_result['error_message'],
                                 error_type=validation_result['error_type'],
                                 FAQ_DATA=FAQ_DATA)

        # Only proceed if validation passes
        # Sanitize Turkish characters in filename after validation passes
        sanitized_filename = sanitize_turkish_filename(file.filename)

        # Reset file stream position before reading
        file.stream.seek(0)

        # Open and convert the image
        img = Image.open(file.stream)

        # Convert to RGB if necessary (required for PDF)
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')
        elif img.mode == 'RGBA':
            # Create white background for transparent images
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background

        # Generate SEO-friendly output filename
        original_name = secure_filename(sanitized_filename)
        conversion_number = get_next_conversion_number()
        output_filename = f"converted-{conversion_number}.pdf"
        output_path = os.path.join(CONVERTED_FOLDER, output_filename)

        # Save as PDF
        img.save(output_path, 'PDF', resolution=100.0, quality=95)

        # Calculate input file size in MB (from validation result)
        input_file_size_mb = validation_result['file_size'] / (1024 * 1024)

        # Update statistics with input file size
        update_stats(original_name, output_filename, input_file_size_mb)

        lang = session.get('language', 'en')
        texts = LANGUAGES.get(lang, LANGUAGES['en'])
        success_message = f"🎉 {original_name} {texts['file_converted_successfully']}"
        flash(success_message, 'success')

        return render_template('index.html',
                             converted_file=output_filename,
                             original_filename=original_name,
                             config=config,
                             settings=settings,
                             stats=get_stats_summary(),
                             lang=lang,
                             texts=LANGUAGES[lang],
                             language_names=LANGUAGE_NAMES,
                             all_languages=LANGUAGES,
                             faq_data=FAQ_DATA.get(lang, FAQ_DATA['en']))

    except Exception as e:
        error_msg = f'Dönüştürme sırasında hata oluştu: {str(e)}'
        log_error('conversion_error', str(e), file.filename if 'file' in locals() else None, ip_address)
        flash(error_msg, 'error')
        return redirect(url_for('index'))

def handle_batch_upload(config, settings, ip_address):
    lang = session.get('language', 'en')
    texts = LANGUAGES.get(lang, LANGUAGES['en'])

    try:
        files = request.files.getlist('files')
        max_batch_files = settings.get('max_batch_files', 20)

        if not files or len(files) == 0:
            flash(texts['please_select_file'], 'error')
            return redirect(url_for('index'))

        if len(files) > max_batch_files:
            flash(f"{texts['max_files_exceeded']} {max_batch_files} {texts['files_can_be_selected']}", 'error')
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

            # Use dynamic max size from admin config
            max_size_mb = config.get('max_upload_size_mb', 10)

            # Validate each file
            validation_result = validate_file_upload(file, 'image_to_pdf', max_size_mb)

            if not validation_result['valid']:
                # Log detailed error information
                error_details = f"{validation_result['error_message']} (Size: {validation_result.get('file_size', 0) / (1024*1024):.1f} MB, Limit: {max_size_mb} MB)"
                log_error('batch_upload_validation_failed', error_details, file.filename, ip_address)

                # Show user-friendly error message
                flash(f'{file.filename}: {validation_result["error_message"]}', 'error')
                continue

            # Only proceed if validation passes
            # Sanitize Turkish characters in filename after validation passes
            sanitized_filename = sanitize_turkish_filename(file.filename)

            try:
                # Reset file stream position before reading
                file.stream.seek(0)

                # Open and convert the image
                img = Image.open(file.stream)

                # Convert to RGB if necessary (required for PDF)
                if img.mode not in ('RGB', 'RGBA'):
                    img = img.convert('RGB')
                elif img.mode == 'RGBA':
                    # Create white background for transparent images
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background

                # Generate SEO-friendly output filename
                original_name = secure_filename(sanitized_filename)
                conversion_number = get_next_conversion_number()
                output_filename = f"converted-{conversion_number}.pdf"
                output_path = os.path.join(batch_folder, output_filename)

                # Save as PDF
                img.save(output_path, 'PDF', resolution=100.0, quality=95)

                # Calculate input file size in MB (from validation result)
                input_file_size_mb = validation_result['file_size'] / (1024 * 1024)
                total_size_mb += input_file_size_mb

                # Update statistics with input file size
                update_stats(original_name, output_filename, input_file_size_mb)

                converted_files.append({
                    'original': original_name,
                    'converted': output_filename,
                    'size_mb': input_file_size_mb
                })

            except Exception as e:
                log_error('batch_conversion_error', str(e), file.filename, ip_address)
                flash(f'{file.filename}: {texts["conversion_error_for_file"]} - {str(e)}', 'error')
                continue

        if not converted_files:
            flash(texts['no_files_converted'], 'error')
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
        texts = LANGUAGES.get(lang, LANGUAGES['en'])
        success_message = f'🎉 {len(converted_files)} {texts["files_converted_successfully"]} {texts["download_zip"]}!'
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
                             stats=get_stats_summary(),
                             lang=lang,
                             texts=LANGUAGES[lang],
                             language_names=LANGUAGE_NAMES,
                             all_languages=LANGUAGES,
                             faq_data=FAQ_DATA.get(lang, FAQ_DATA['en']))

    except Exception as e:
        error_msg = f'Toplu dönüştürme sırasında hata oluştu: {str(e)}'
        log_error('batch_conversion_error', str(e), None, ip_address)
        flash(error_msg, 'error')
        return redirect(url_for('index'))

# SITEMAP AND ROBOTS.TXT GENERATION
@app.route('/sitemap.xml')
def sitemap():
    """Generate dynamic sitemap.xml based on settings"""
    settings = load_settings()
    base_url = request.url_root.rstrip('/')

    # Check if auto sitemap is enabled
    if not settings.get('auto_sitemap', True):
        # Return basic sitemap.xml if disabled
        sitemap_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>''' + base_url + '''</loc>
        <lastmod>''' + datetime.now().strftime('%Y-%m-%d') + '''</lastmod>
        <changefreq>daily</changefreq>
        <priority>1.0</priority>
    </url>
</urlset>'''
        return Response(sitemap_xml, mimetype='application/xml')

    # Get configuration from settings
    homepage_priority = settings.get('homepage_priority', '1.0')
    changefreq = settings.get('sitemap_changefreq', 'daily')
    include_hreflang = settings.get('sitemap_hreflang', True) and settings.get('enable_hreflang', True)

    # Define all routes with their priorities and change frequencies
    routes = [
        {'url': '', 'priority': homepage_priority, 'changefreq': changefreq},  # Homepage
    ]

    # Add extra pages from settings
    extra_pages = settings.get('sitemap_extra_pages', '').strip()
    if extra_pages:
        for page in extra_pages.split('\n'):
            page = page.strip()
            if page and not page.startswith('#'):  # Skip comments
                page_url = page.lstrip('/')  # Remove leading slash if present
                routes.append({
                    'url': page_url,
                    'priority': '0.6',
                    'changefreq': 'monthly'
                })

    # Get enabled languages from settings
    enabled_languages = list(LANGUAGES.keys())

    # Start sitemap XML
    sitemap_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'''

    if include_hreflang:
        sitemap_xml += '''
        xmlns:xhtml="http://www.w3.org/1999/xhtml"'''

    sitemap_xml += '>'

    for route in routes:
        for lang in enabled_languages:
            if route['url']:
                url = f"{base_url}/{route['url']}?lang={lang}"
            else:
                url = f"{base_url}/?lang={lang}"

            # Add hreflang alternates if enabled
            alternates = ""
            if include_hreflang:
                for alt_lang in enabled_languages:
                    if route['url']:
                        alt_url = f"{base_url}/{route['url']}?lang={alt_lang}"
                    else:
                        alt_url = f"{base_url}/?lang={alt_lang}"
                    alternates += f'\n        <xhtml:link rel="alternate" hreflang="{alt_lang}" href="{alt_url}"/>'

            sitemap_xml += f'''
    <url>
        <loc>{url}</loc>
        <lastmod>{datetime.now().strftime('%Y-%m-%d')}</lastmod>
        <changefreq>{route['changefreq']}</changefreq>
        <priority>{route['priority']}</priority>{alternates}
    </url>'''

    sitemap_xml += '''
</urlset>'''

    return Response(sitemap_xml, mimetype='application/xml')

@app.route('/robots.txt')
def robots():
    """Generate dynamic robots.txt based on settings"""
    settings = load_settings()
    base_url = request.url_root
    sitemap_url = urljoin(base_url, 'sitemap.xml')

    # Check if auto robots is enabled
    if not settings.get('auto_robots', True):
        # Return basic robots.txt if disabled
        robots_txt = f'''User-agent: *
Allow: /

Sitemap: {sitemap_url}'''
        return Response(robots_txt, mimetype='text/plain')

    robots_txt = 'User-agent: *\n'

    # Add allowed paths
    allow_paths = settings.get('robots_allow', '/').strip().split('\n')
    for path in allow_paths:
        if path.strip():
            robots_txt += f'Allow: {path.strip()}\n'

    # Add disallowed paths
    disallow_paths = settings.get('robots_disallow', '/admin\n/login\n/logout\n/download/\n/uploads/\n/converted/').strip().split('\n')
    for path in disallow_paths:
        if path.strip():
            robots_txt += f'Disallow: {path.strip()}\n'

    # Add extra content
    extra_content = settings.get('robots_extra', '').strip()
    if extra_content:
        robots_txt += f'\n{extra_content}\n'

    # Add sitemap URL
    robots_txt += f'\nSitemap: {sitemap_url}'

    return Response(robots_txt, mimetype='text/plain')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = check_user_credentials(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('admin_panel'))
        else:
            flash('Kullanıcı adı veya şifre hatalı!', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Başarıyla çıkış yapıldı.', 'success')
    return redirect(url_for('login'))



@app.route('/static/images/<filename>')
def serve_image(filename):
    """Serve uploaded images"""
    return send_file(os.path.join(IMAGES_FOLDER, filename))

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

@app.route('/admin')
@login_required
def admin_panel():
    """Admin panel with statistics and controls"""
    try:
        stats = load_stats()
        settings = load_settings()
        config = load_config()
        users_data = load_users()

        # Calculate additional statistics
        total_disk_usage = get_folder_size(UPLOAD_FOLDER) + get_folder_size(CONVERTED_FOLDER)

        # Get last 5 conversions
        recent_conversions = []
        if stats.get('conversions'):
            recent_conversions = sorted(stats['conversions'],
                                     key=lambda x: x['timestamp'], reverse=True)[:5]

        # Calculate daily stats for chart (last 7 days)
        daily_stats = []
        end_date = datetime.now()

        for i in range(6, -1, -1):  # Last 7 days
            date = end_date - timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')

            # Count conversions for this date
            count = 0
            if stats.get('conversions'):
                count = len([c for c in stats['conversions']
                           if c['timestamp'].startswith(date_str)])

            daily_stats.append({
                'date': date_str,
                'count': count
            })

        # Prepare stats with additional info
        enhanced_stats = {
            'total_conversions': stats.get('total_conversions', 0),
            'total_data_mb': round(stats.get('total_data_mb', 0), 2),
            'average_size_mb': round(stats.get('total_data_mb', 0) / max(stats.get('total_conversions', 1), 1), 2),
            'last_5_conversions': recent_conversions,
            'last_updated': stats.get('last_updated', datetime.now().isoformat())
        }

        # Get IP logs and user data
        ip_logs = get_ip_logs()
        all_users = users_data.get('users', [])

        return render_template('admin.html',
                             current_user=session.get('username'),
                             stats=enhanced_stats,
                             daily_stats=daily_stats,
                             total_disk_usage=round(total_disk_usage, 2),
                             settings=settings,
                             config=config,
                             ip_logs=ip_logs,
                             all_users=all_users,
                             languages=LANGUAGES,
                             language_names=LANGUAGE_NAMES)

    except Exception as e:
        flash(f'Admin panel yüklenirken hata oluştu: {str(e)}', 'error')
        return redirect(url_for('login'))

@app.route('/admin/kaydet', methods=['POST'])
@login_required
def save_admin_config():
    try:
        config = {
            'max_upload_size_mb': float(request.form.get('max_upload_size_mb', 10)),
            'delete_after_minutes': int(request.form.get('delete_after_minutes', 60)), # Changed from hours to minutes
            'ads_code': request.form.get('ads_code', ''),
            'success_message': request.form.get('success_message', DEFAULT_CONFIG['success_message'])
        }

        save_config(config)
        flash('Ayarlar başarıyla kaydedildi!', 'success')
    except Exception as e:
        flash(f'Ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/ayarlar-kaydet', methods=['POST'])
@login_required
def save_admin_settings():
    try:
        settings = load_settings()

        # Basic settings
        settings.update({
            'theme': request.form.get('theme', 'dark'),
            'ad_placement': request.form.get('ad_placement', 'after_conversion'),
            'custom_ad_code': request.form.get('custom_ad_code', ''),
            'max_batch_files': int(request.form.get('max_batch_files', 20)),
            'seo_title': request.form.get('seo_title', DEFAULT_SETTINGS['seo_title']),
            'seo_description': request.form.get('seo_description', DEFAULT_SETTINGS['seo_description']),
            'footer_text': request.form.get('footer_text', DEFAULT_SETTINGS['footer_text'])
        })

        save_settings(settings)
        flash('Ayarlar başarıyla kaydedildi!', 'success')
    except Exception as e:
        flash(f'Ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/seo-kaydet', methods=['POST'])
@login_required
def save_seo_settings():
    try:
        settings = load_settings()

        # SEO settings
        settings.update({
            'google_analytics_id': request.form.get('google_analytics_id', ''),
            'google_search_console_id': request.form.get('google_search_console_id', ''),
            'enable_hreflang': request.form.get('enable_hreflang') == 'on',
            'structured_data_software': request.form.get('structured_data_software', ''),
            'structured_data_faq': request.form.get('structured_data_faq', ''),
            'preload_fonts': request.form.get('preload_fonts', ''),
            'preload_css': request.form.get('preload_css', ''),
            'seo_keywords': request.form.get('seo_keywords', '')
        })

        # Multilingual SEO settings
        for lang in LANGUAGES.keys():
            title_key = f'seo_title_{lang}'
            desc_key = f'meta_description_{lang}'
            keywords_key = f'seo_keywords_{lang}'

            if request.form.get(title_key):
                if 'language_titles' not in settings:
                    settings['language_titles'] = {}
                settings['language_titles'][lang] = request.form.get(title_key)

            if request.form.get(desc_key):
                if 'language_meta_descriptions' not in settings:
                    settings['language_meta_descriptions'] = {}
                settings['language_meta_descriptions'][lang] = request.form.get(desc_key)

            if request.form.get(keywords_key):
                if 'language_keywords' not in settings:
                    settings['language_keywords'] = {}
                settings['language_keywords'][lang] = request.form.get(keywords_key)

        # Robots.txt settings
        settings.update({
            'auto_robots': request.form.get('auto_robots') == 'on',
            'robots_disallow': request.form.get('robots_disallow', ''),
            'robots_allow': request.form.get('robots_allow', ''),
            'robots_extra': request.form.get('robots_extra', '')
        })

        # Sitemap.xml settings
        settings.update({
            'auto_sitemap': request.form.get('auto_sitemap') == 'on',
            'homepage_priority': request.form.get('homepage_priority', '1.0'),
            'sitemap_changefreq': request.form.get('sitemap_changefreq', 'daily'),
            'sitemap_hreflang': request.form.get('sitemap_hreflang') == 'on',
            'sitemap_extra_pages': request.form.get('sitemap_extra_pages', '')
        })

        save_settings(settings)
        flash('SEO ayarları başarıyla kaydedildi!', 'success')
    except Exception as e:
        flash(f'SEO ayarları kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/kullanici-ekle', methods=['POST'])
@login_required
def add_user():
    try:
        users_data = load_users()

        new_user = {
            'id': max([u['id'] for u in users_data['users']], default=0) + 1,
            'username': request.form.get('username'),
            'password': request.form.get('password'),
            'role': request.form.get('role', 'admin'),
            'created_at': datetime.now().isoformat(),
            'last_login': None
        }

        # Check if username already exists
        if any(u['username'] == new_user['username'] for u in users_data['users']):
            flash('Bu kullanıcı adı zaten mevcut!', 'error')
        else:
            users_data['users'].append(new_user)
            save_users(users_data)
            flash('Kullanıcı başarıyla eklendi!', 'success')
    except Exception as e:
        flash(f'Kullanıcı eklenirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/kullanici-sil/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    try:
        users_data = load_users()

        # Don't allow deleting the current user
        if user_id == session.get('user_id'):
            flash('Kendi hesabınızı silemezsiniz!', 'error')
        else:
            users_data['users'] = [u for u in users_data['users'] if u['id'] != user_id]
            save_users(users_data)
            flash('Kullanıcı başarıyla silindi!', 'success')
    except Exception as e:
        flash(f'Kullanıcı silinirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/kullanici-duzenle/<int:user_id>', methods=['POST'])
@login_required
def edit_user(user_id):
    try:
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role', 'admin')

        if update_user(user_id, username, password if password else None, role):
            flash('Kullanıcı başarıyla güncellendi!', 'success')
        else:
            flash('Kullanıcı güncellenirken hata oluştu!', 'error')
    except Exception as e:
        flash(f'Kullanıcı güncellenirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/save-multilingual-seo', methods=['POST'])
@login_required
def save_multilingual_seo():
    """Handle multilingual site content and SEO settings"""
    try:
        settings = load_settings()

        # Initialize dictionaries if they don't exist
        if 'language_titles' not in settings:
            settings['language_titles'] = {}
        if 'language_meta_descriptions' not in settings:
            settings['language_meta_descriptions'] = {}
        if 'language_keywords' not in settings:
            settings['language_keywords'] = {}

        # Process each language
        for lang_code in LANGUAGES.keys():
            # Site titles
            title_field = f'site_title_{lang_code}'
            if request.form.get(title_field):
                settings['language_titles'][lang_code] = request.form.get(title_field).strip()

            # Meta descriptions
            desc_field = f'meta_description_{lang_code}'
            if request.form.get(desc_field):
                settings['language_meta_descriptions'][lang_code] = request.form.get(desc_key)

            # Keywords
            keywords_field = f'keywords_{lang_code}'
            if request.form.get(keywords_field):
                settings['language_keywords'][lang_code] = request.form.get(keywords_field).strip()

        # Handle Open Graph and other meta settings
        settings['og_image_url'] = request.form.get('og_image_url', '')
        settings['og_image_width'] = request.form.get('og_image_width', '1200')
        settings['og_image_height'] = request.form.get('og_image_height', '630')
        settings['structured_data_software'] = request.form.get('structured_data_software', '')
        settings['structured_data_faq'] = request.form.get('structured_data_faq', '')
        settings['preload_fonts'] = request.form.get('preload_fonts', '')
        settings['preload_css'] = request.form.get('preload_css', '')

        save_settings(settings)
        flash('Çok dilli içerik ayarları başarıyla kaydedildi!', 'success')

    except Exception as e:
        flash(f'Çok dilli ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/save-settings', methods=['POST'])
@login_required
def save_admin_settings_new():
    try:
        settings = load_settings()
        config = load_config()
        settings_type = request.form.get('settings_type')

        if settings_type == 'general':
            # General settings
            config['max_upload_size_mb'] = float(request.form.get('max_upload_size', 10))
            settings['max_batch_files'] = int(request.form.get('max_batch_files', 20))
            settings['footer_text'] = request.form.get('footer_text', '')
            settings['custom_css'] = request.form.get('custom_css', '')
            save_config(config)

        elif settings_type == 'seo':
            # SEO settings
            settings['seo_title'] = request.form.get('seo_title', '')
            settings['seo_description'] = request.form.get('seo_description', '')
            settings['google_analytics_id'] = request.form.get('google_analytics_id', '')
            settings['google_search_console_id'] = request.form.get('google_search_console_id', '')
            settings['seo_keywords'] = request.form.get('seo_keywords', '')

            # Multilingual SEO settings
            for lang in LANGUAGES.keys():
                title_key = f'seo_title_{lang}'
                desc_key = f'meta_description_{lang}'
                keywords_key = f'seo_keywords_{lang}'

                if request.form.get(title_key):
                    if 'language_titles' not in settings:
                        settings['language_titles'] = {}
                    settings['language_titles'][lang] = request.form.get(title_key)

                if request.form.get(desc_key):
                    if 'language_meta_descriptions' not in settings:
                        settings['language_meta_descriptions'] = {}
                    settings['language_meta_descriptions'][lang] = request.form.get(desc_key)

                if request.form.get(keywords_key):
                    if 'language_keywords' not in settings:
                        settings['language_keywords'] = {}
                    settings['language_keywords'][lang] = request.form.get(keywords_key)

        elif settings_type == 'system':
            # System settings
            config['delete_after_minutes'] = int(request.form.get('auto_cleanup_minutes', 60))
            save_config(config)

        save_settings(settings)
        flash('Ayarlar başarıyla kaydedildi!', 'success')
    except Exception as e:
        flash(f'Ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/clear-cache', methods=['POST'])
@login_required
def clear_cache():
    """Clear application cache"""
    try:
        # Clean up converted and upload folders
        for folder in [UPLOAD_FOLDER, CONVERTED_FOLDER]:
            if os.path.exists(folder):
                for filename in os.listdir(folder):
                    file_path = os.path.join(folder, filename)
                    if os.path.isfile(file_path):
                        os.remove(file_path)

        return jsonify({'success': True, 'message': 'Cache cleared successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/admin/optimize-db', methods=['POST'])
@login_required
def optimize_database():
    """Optimize database by cleaning old logs"""
    try:
        # Clean old visitor logs
        if os.path.exists(VISITOR_LOG_FILE):
            with open(VISITOR_LOG_FILE, 'r', encoding='utf-8') as f:
                visitor_log = json.load(f)

            # Keep only last 500 visitors
            if len(visitor_log) > 500:
                visitor_log = visitor_log[-500:]
                with open(VISITOR_LOG_FILE, 'w', encoding='utf-8') as f:
                    json.dump(visitor_log, f, ensure_ascii=False, indent=2)

        # Clean old error logs
        if os.path.exists(ERROR_LOG_FILE):
            with open(ERROR_LOG_FILE, 'r', encoding='utf-8') as f:
                error_log = json.load(f)

            # Keep only last 100 errors
            if len(error_log) > 100:
                error_log = error_log[-100:]
                with open(ERROR_LOG_FILE, 'w', encoding='utf-8') as f:
                    json.dump(error_log, f, ensure_ascii=False, indent=2)

        return jsonify({'success': True, 'message': 'Database optimized successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/admin/sifre-degistir', methods=['POST'])
@login_required
def change_password():
    try:
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if new_password != confirm_password:
            flash('Yeni şifreler eşleşmiyor!', 'error')
        else:
            users_data = load_users()
            for user in users_data['users']:
                if user['id'] == session.get('user_id'):
                    if user['password'] == current_password:
                        user['password'] = new_password
                        save_users(users_data)
                        flash('Şifreniz başarıyla değiştirildi!', 'success')
                    else:
                        flash('Mevcut şifre hatalı!', 'error')
                    break
    except Exception as e:
        flash(f'Şifre değiştirilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/save-branding', methods=['POST'])
@login_required
def save_branding():
    """Handle site branding settings"""
    settings = load_settings()

    try:
        # Update site name and subtitle
        settings['site_name'] = request.form.get('site_name', 'Dijita Panel')
        settings['site_subtitle'] = request.form.get('site_subtitle', 'Gelişmiş Kontrol Merkezi')

        # Handle admin logo upload
        if 'admin_logo' in request.files:
            admin_logo_file = request.files['admin_logo']
            if admin_logo_file.filename != '':
                admin_logo_url = save_uploaded_image(admin_logo_file, 'admin_logo')
                if admin_logo_url:
                    # Remove old admin logo if exists
                    if settings.get('admin_logo_url'):
                        old_path = os.path.join('static', 'images', os.path.basename(settings['admin_logo_url']))
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    settings['admin_logo_url'] = admin_logo_url
                    flash('Admin logosu başarıyla yüklendi!', 'success')
                else:
                    flash('Admin logosu yükleme hatası! Geçerli bir resim dosyası seçin.', 'error')

        save_settings(settings)
        flash('Site branding ayarları başarıyla kaydedildi!', 'success')

    except Exception as e:
        flash(f'Branding ayarları kaydedilirken hata oluştu: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))

@app.route('/admin/upload-images', methods=['POST'])
@login_required
def upload_images():
    """Handle image uploads (logo, favicon, og_image) and logo dimensions"""
    settings = load_settings()

    try:
        # Handle logo upload
        if 'logo' in request.files:
            logo_file = request.files['logo']
            if logo_file.filename != '':
                logo_url = save_uploaded_image(logo_file, 'logo')
                if logo_url:
                    # Remove old logo if exists
                    if settings.get('logo_url'):
                        old_path = os.path.join('static', 'images', os.path.basename(settings['logo_url']))
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    settings['logo_url'] = logo_url
                    flash('Logo başarıyla yüklendi!', 'success')
                else:
                    flash('Logo yükleme hatası! Geçerli bir resim dosyası seçin.', 'error')

        # Handle logo dimensions
        if 'logo_desktop_width' in request.form:
            settings['logo_desktop_width'] = request.form['logo_desktop_width']
        if 'logo_desktop_height' in request.form:
            settings['logo_desktop_height'] = request.form['logo_desktop_height']
        if 'logo_mobile_width' in request.form:
            settings['logo_mobile_width'] = request.form['logo_mobile_width']
        if 'logo_mobile_height' in request.form:
            settings['logo_mobile_height'] = request.form['logo_mobile_height']

        # Handle favicon upload
        if 'favicon' in request.files:
            favicon_file = request.files['favicon']
            if favicon_file.filename != '':
                favicon_url = save_uploaded_image(favicon_file, 'favicon')
                if favicon_url:
                    # Remove old favicon if exists
                    if settings.get('favicon_url'):
                        old_path = os.path.join('static', 'images', os.path.basename(settings['favicon_url']))
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    settings['favicon_url'] = favicon_url
                    flash('Favicon başarıyla yüklendi!', 'success')
                else:
                    flash('Favicon yükleme hatası! Geçerli bir resim dosyası seçin.', 'error')

        # Handle OG image upload
        if 'og_image' in request.files:
            og_image_file = request.files['og_image']
            if og_image_file.filename != '':
                og_image_url = save_uploaded_image(og_image_file, 'og_image')
                if og_image_url:
                    # Remove old OG image if exists
                    if settings.get('og_image_url'):
                        old_path = os.path.join('static', 'images', os.path.basename(settings['og_image_url']))
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    settings['og_image_url'] = og_image_url
                    flash('Open Graph resmi başarıyla yüklendi!', 'success')
                else:
                    flash('Open Graph resmi yükleme hatası! Geçerli bir resim dosyası seçin.', 'error')

        # Update OG image dimensions if provided
        og_width = request.form.get('og_image_width')
        og_height = request.form.get('og_image_height')
        if og_width:
            settings['og_image_width'] = og_width
        if og_height:
            settings['og_image_height'] = og_height

        save_settings(settings)

    except Exception as e:
        flash(f'Resim yükleme hatası: {str(e)}', 'error')

    return redirect(url_for('admin_panel'))


@app.route('/admin/istatistik-csv')
@login_required
def download_stats_csv():
    stats = load_stats()
    settings = load_settings()

    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(['Tarih', 'Saat', 'Orijinal Dosya', 'PDF Dosya', 'Boyut (MB)'])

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

@app.route('/admin/istatistik-temizle', methods=['POST'])
@login_required
def clear_stats():
    try:
        save_stats(DEFAULT_STATS.copy())
        flash('İstatistikler başarıyla temizlendi!', 'success')
    except Exception as e:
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

    app.run(host='0.0.0.0', port=5000, debug=True)