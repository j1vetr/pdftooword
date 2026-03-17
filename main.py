from flask import Flask, request, render_template, send_file, flash, redirect, url_for, Response, jsonify, session
from docx import Document
from docx.shared import Inches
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
import pdfplumber
import PyPDF2

# Extended Multilingual content with 9 languages - SEO Optimized
LANGUAGES = {
    'en': {
        'title': 'Free PDF to Word Converter Online - PDF DOCX | No Sign-up Required',
        'description': 'Convert PDF files to Word documents online free. Fast, secure PDF-to-Word conversion with perfect formatting preservation. Batch convert multiple PDFs to DOCX instantly.',
        'main_heading': 'Free Online PDF to Word Converter',
        'subtitle': 'Convert PDF files to Word DOCX format instantly - No registration required',
        'conversion_title': 'PDF to Word Converter',
        'conversion_subtitle': 'Convert PDF files to Word DOCX format instantly - No registration required',
        'upload_button': 'Select PDF and Convert to Word',
        'batch_upload_button': 'Batch Convert to Word',
        'drag_drop': 'Drag PDF files here or click to select',
        'drag_drop_batch': 'Drag multiple PDFs here or click to select (Batch Word Conversion)',
        'supported_formats': 'Supported formats: PDF',
        'max_size': 'Maximum file size:',
        'max_files': 'Maximum files:',
        'single_mode': 'Single PDF to Word',
        'batch_mode': 'Batch PDF to Word',
        'feature1_title': '⚡ Lightning-Fast Word Conversion',
        'feature1_desc': 'Convert your PDF files to high-quality Word format in seconds with our optimized processing engine',
        'feature2_title': '🔒 100% Secure & Private',
        'feature2_desc': 'Your files are processed on secure SSL-encrypted servers and automatically deleted after conversion for complete privacy',
        'feature3_title': '💎 Perfect Formatting Preserved',
        'feature3_desc': 'Original text formatting, layout and structure are perfectly preserved during the conversion process to Word',
        'faq_title': 'Frequently Asked Questions About PDF to Word Conversion',
        'download_button': 'Download Converted Word File',
        'language_selector': 'Language',
        # Post-conversion messages
        'conversion_completed': 'Conversion Completed! 🎉',
        'file_converted_successfully': 'has been successfully converted to Word format.',
        'batch_conversion_completed': 'Batch Conversion Completed! 🎉',
        'files_converted_successfully': 'files have been successfully converted to Word format.',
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
        'only_pdf_accepted': 'Only PDF files are accepted',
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
        'title': 'Ücretsiz PDF Word Dönüştürücü - PDF DOCX Çevirici | Kayıt Gerektirmez',
        'description': 'PDF dosyalarını ücretsiz Word belgelerine dönüştürün. Hızlı, güvenli PDF-Word çevirici, mükemmel format koruması. Toplu PDF Word dönüştürme işlemi.',
        'main_heading': 'Ücretsiz Online PDF to Word Dönüştürücü',
        'subtitle': 'PDF dosyalarını anında Word DOCX formatına çevirin - Kayıt gerekmez',
        'conversion_title': 'PDF Word Dönüştürücü',
        'conversion_subtitle': 'PDF dosyalarını anında Word DOCX formatına çevirin - Kayıt gerekmez',
        'upload_button': 'PDF Seç ve Word\'e Dönüştür',
        'batch_upload_button': 'Toplu Word Dönüştürme',
        'drag_drop': 'PDF dosyalarını buraya sürükleyin veya tıklayın',
        'drag_drop_batch': 'Birden fazla PDF\'i buraya sürükleyin veya tıklayın (Toplu Word Dönüştürme)',
        'supported_formats': 'Desteklenen formatlar: PDF',
        'max_size': 'Maksimum dosya boyutu:',
        'max_files': 'Maksimum dosya sayısı:',
        'single_mode': 'Tek PDF Word\'e',
        'batch_mode': 'Toplu PDF Word\'e',
        'feature1_title': '⚡ Yıldırım Hızında Word Dönüştürme',
        'feature1_desc': 'Optimize edilmiş işleme motorumuzla PDF dosyalarınızı saniyeler içinde yüksek kaliteli Word formatına dönüştürün',
        'feature2_title': '🔒 %100 Güvenli ve Gizli',
        'feature2_desc': 'Dosyalarınız güvenli SSL şifreli sunucularda işlenir ve tam gizlilik için dönüştürme sonrası otomatik silinir',
        'feature3_title': '💎 Mükemmel Format Korunur',
        'feature3_desc': 'Orijinal metin formatı, düzen ve yapı Word\'e dönüştürme işlemi sırasında mükemmel şekilde korunur',
        'faq_title': 'PDF Word Dönüştürme Hakkında Sıkça Sorulan Sorular',
        'download_button': 'Dönüştürülen Word Dosyasını İndir',
        'language_selector': 'Dil',
        # Post-conversion messages
        'conversion_completed': 'Dönüştürme Tamamlandı! 🎉',
        'file_converted_successfully': 'dosyanız başarıyla Word formatına dönüştürüldü.',
        'batch_conversion_completed': 'Toplu Dönüştürme Tamamlandı! 🎉',
        'files_converted_successfully': 'dosya başarıyla Word formatına dönüştürüldü.',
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
        'only_pdf_accepted': 'Sadece PDF dosyaları kabul edilmektedir',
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
        'title': 'Convertidor Gratuito de PDF a Word Online - PDF DOCX | Sin Registro',
        'description': 'Convierte archivos PDF a documentos Word gratis online. Conversión rápida y segura de PDF a Word con preservación perfecta del formato. Convierte múltiples PDFs a DOCX al instante.',
        'main_heading': 'Convertidor Gratuito de PDF a Word Online',
        'subtitle': 'Convierte archivos PDF a formato Word DOCX al instante - Sin registro requerido',
        'conversion_title': 'Convertidor de PDF a Word',
        'conversion_subtitle': 'Convierte archivos PDF a formato Word DOCX al instante - Sin registro requerido',
        'upload_button': 'Seleccionar PDF y Convertir a Word',
        'batch_upload_button': 'Conversión por Lotes a Word',
        'drag_drop': 'Arrastra archivos PDF aquí o haz clic para seleccionar',
        'drag_drop_batch': 'Arrastra múltiples PDFs aquí o haz clic para seleccionar (Conversión por Lotes a Word)',
        'supported_formats': 'Formatos soportados: PDF',
        'max_size': 'Tamaño máximo de archivo:',
        'max_files': 'Máximo de archivos:',
        'single_mode': 'PDF Individual a Word',
        'batch_mode': 'PDF por Lotes a Word',
        'feature1_title': '⚡ Conversión a Word Ultra Rápida',
        'feature1_desc': 'Convierte tus archivos PDF a formato Word de alta calidad en segundos con nuestro motor de procesamiento optimizado',
        'feature2_title': '🔒 100% Seguro y Privado',
        'feature2_desc': 'Tus archivos se procesan en servidores seguros con cifrado SSL y se eliminan automáticamente después de la conversión para completa privacidad',
        'feature3_title': '💎 Formato Perfectamente Preservado',
        'feature3_desc': 'El formato de texto original, diseño y estructura se preservan perfectamente durante el proceso de conversión a Word',
        'faq_title': 'Preguntas Frecuentes sobre Conversión de PDF a Word',
        'download_button': 'Descargar Archivo Word Convertido',
        'language_selector': 'Idioma',
        # Post-conversion messages
        'conversion_completed': '¡Conversión Completada! 🎉',
        'file_converted_successfully': 'ha sido convertido exitosamente a formato Word.',
        'batch_conversion_completed': '¡Conversión por Lotes Completada! 🎉',
        'files_converted_successfully': 'archivos han sido convertidos exitosamente a formato Word.',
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
        'only_pdf_accepted': 'Solo se aceptan archivos PDF',
        'file_too_large': 'El tamaño del archivo es muy grande. Máximo',
        'can_upload': 'MB se pueden subir.',
        'conversion_error': 'Ocurrió un error durante la conversión:',
        'batch_conversion_error': 'Ocurrió un error durante la conversión por lotes:',
        'no_files_converted': 'No se pudieron convertir archivos',
        'max_files_exceeded': 'Máximo',
        'files_can_be_selected': 'archivos pueden ser seleccionados',
        'file_too_large_max': 'Tamaño de archivo muy grande (Máx:',
        'mb_per_file': 'MB por archivo)',
        'conversion_error_for_file': 'Error de conversión',
        # Dynamic content
        'converting': 'Convirtiendo...',
        'converting_files': 'Convirtiendo archivos...',
        'per_file': 'por archivo',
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
        'pdf_merge_tool_title': 'Combinar Archivos PDF',
        'pdf_merge_tool_desc': 'Combina múltiples archivos PDF en uno',
        'pdf_split_tool_title': 'Dividir Archivos PDF',
        'pdf_split_tool_desc': 'Divide PDF en múltiples archivos',
        'share_title': 'Comparte este convertidor',
        'try_now': 'Pruébalo ahora'
    },
    'de': {
        'title': 'Kostenloser PDF zu Word Konverter Online - PDF DOCX | Keine Anmeldung Erforderlich',
        'description': 'PDF-Dateien kostenlos online in Word-Dokumente konvertieren. Schnelle, sichere PDF-zu-Word-Konvertierung mit perfekter Formaterhaltung. Mehrere PDFs sofort zu DOCX stapelkonvertieren.',
        'main_heading': 'Kostenloser Online PDF zu Word Konverter',
        'subtitle': 'PDF-Dateien sofort in Word DOCX-Format konvertieren - Keine Registrierung erforderlich',
        'conversion_title': 'PDF zu Word Konverter',
        'conversion_subtitle': 'PDF-Dateien sofort in Word DOCX-Format konvertieren - Keine Registrierung erforderlich',
        'upload_button': 'PDF Auswählen und zu Word Konvertieren',
        'batch_upload_button': 'Stapel-Konvertierung zu Word',
        'drag_drop': 'PDF-Dateien hier hinziehen oder klicken zum Auswählen',
        'drag_drop_batch': 'Mehrere PDFs hier hinziehen oder klicken zum Auswählen (Stapel-Word-Konvertierung)',
        'supported_formats': 'Unterstützte Formate: PDF',
        'max_size': 'Maximale Dateigröße:',
        'max_files': 'Maximale Dateien:',
        'single_mode': 'Einzel-PDF zu Word',
        'batch_mode': 'Stapel-PDF zu Word',
        'feature1_title': '⚡ Blitzschnelle Word-Konvertierung',
        'feature1_desc': 'Konvertiere deine PDF-Dateien in Sekunden zu hochwertigem Word-Format mit unserer optimierten Verarbeitungs-Engine',
        'feature2_title': '🔒 100% Sicher & Privat',
        'feature2_desc': 'Deine Dateien werden auf sicheren SSL-verschlüsselten Servern verarbeitet und nach der Konvertierung automatisch gelöscht für komplette Privatsphäre',
        'feature3_title': '💎 Perfekte Formatierung Erhalten',
        'feature3_desc': 'Ursprüngliche Textformatierung, Layout und Struktur werden während des Konvertierungsprozesses zu Word perfekt erhalten',
        'faq_title': 'Häufig Gestellte Fragen zur PDF zu Word Konvertierung',
        'download_button': 'Konvertierte Word-Datei Herunterladen',
        'language_selector': 'Sprache',
        # Post-conversion messages
        'conversion_completed': 'Konvertierung Abgeschlossen! 🎉',
        'file_converted_successfully': 'wurde erfolgreich in Word-Format konvertiert.',
        'batch_conversion_completed': 'Stapel-Konvertierung Abgeschlossen! 🎉',
        'files_converted_successfully': 'Dateien wurden erfolgreich in Word-Format konvertiert.',
        'total_size': 'Gesamtgröße:',
        'new_conversion': 'Neue Konvertierung',
        'download_zip': 'ZIP-Datei Herunterladen',
        'converted_files': 'Konvertierte Dateien:',
        'selected_file': 'Ausgewählte Datei:',
        'selected_files': 'Ausgewählte Dateien:',
        'files': 'Dateien',
        # Error messages
        'please_select_file': 'Bitte wähle eine Datei aus',
        'no_file_selected': 'Keine Datei ausgewählt',
        'only_pdf_accepted': 'Nur PDF-Dateien werden akzeptiert',
        'file_too_large': 'Dateigröße ist zu groß. Maximum',
        'can_upload': 'MB können hochgeladen werden.',
        'conversion_error': 'Ein Fehler ist während der Konvertierung aufgetreten:',
        'batch_conversion_error': 'Ein Fehler ist während der Stapel-Konvertierung aufgetreten:',
        'no_files_converted': 'Keine Dateien konnten konvertiert werden',
        'max_files_exceeded': 'Maximum',
        'files_can_be_selected': 'Dateien können ausgewählt werden',
        'file_too_large_max': 'Dateigröße zu groß (Max:',
        'mb_per_file': 'MB pro Datei)',
        'conversion_error_for_file': 'Konvertierungsfehler',
        # Dynamic content
        'converting': 'Konvertiere...',
        'converting_files': 'Konvertiere Dateien...',
        'per_file': 'pro Datei',
        # Other Tools section
        'other_tools_title': 'Andere Tools',
        'other_tools_subtitle': 'Weitere Konvertierungstools für deine Bedürfnisse',
        'pdf_tool_title': 'PDF zu JPG / PNG',
        'pdf_tool_desc': 'PDF-Dateien zu Bildern konvertieren',
        'jpg_png_tool_title': 'JPG ⇄ PNG Konverter',
        'jpg_png_tool_desc': 'Zwischen JPG und PNG Formaten konvertieren',
        'image_pdf_tool_title': 'Bild zu PDF',
        'image_pdf_tool_desc': 'HEIC, PNG, JPG, WEBP, BMP zu PDF konvertieren',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'Zwischen PDF und Word Dokumenten konvertieren',
        'pdf_merge_tool_title': 'PDF-Dateien Zusammenführen',
        'pdf_merge_tool_desc': 'Mehrere PDF-Dateien zu einer kombinieren',
        'pdf_split_tool_title': 'PDF-Dateien Aufteilen',
        'pdf_split_tool_desc': 'PDF in mehrere Dateien aufteilen',
        'share_title': 'Diesen Konverter teilen',
        'try_now': 'Jetzt ausprobieren'
    },
    'fr': {
        'title': 'Convertisseur PDF vers Word Gratuit en Ligne - PDF DOCX | Aucune Inscription Requise',
        'description': 'Convertissez des fichiers PDF en documents Word gratuitement en ligne. Conversion PDF vers Word rapide et sécurisée avec préservation parfaite du format. Convertissez plusieurs PDFs en DOCX instantanément.',
        'main_heading': 'Convertisseur PDF vers Word Gratuit en Ligne',
        'subtitle': 'Convertissez des fichiers PDF au format Word DOCX instantanément - Aucune inscription requise',
        'conversion_title': 'Convertisseur PDF vers Word',
        'conversion_subtitle': 'Convertissez des fichiers PDF au format Word DOCX instantanément - Aucune inscription requise',
        'upload_button': 'Sélectionner PDF et Convertir vers Word',
        'batch_upload_button': 'Conversion par Lots vers Word',
        'drag_drop': 'Glissez les fichiers PDF ici ou cliquez pour sélectionner',
        'drag_drop_batch': 'Glissez plusieurs PDFs ici ou cliquez pour sélectionner (Conversion par Lots vers Word)',
        'supported_formats': 'Formats supportés: PDF',
        'max_size': 'Taille maximale de fichier:',
        'max_files': 'Fichiers maximum:',
        'single_mode': 'PDF Unique vers Word',
        'batch_mode': 'PDF par Lots vers Word',
        'feature1_title': '⚡ Conversion Word Ultra-Rapide',
        'feature1_desc': 'Convertissez vos fichiers PDF en format Word de haute qualité en secondes avec notre moteur de traitement optimisé',
        'feature2_title': '🔒 100% Sécurisé et Privé',
        'feature2_desc': 'Vos fichiers sont traités sur des serveurs sécurisés cryptés SSL et automatiquement supprimés après conversion pour une confidentialité complète',
        'feature3_title': '💎 Formatage Parfaitement Préservé',
        'feature3_desc': 'Le formatage de texte original, la mise en page et la structure sont parfaitement préservés pendant le processus de conversion vers Word',
        'faq_title': 'Questions Fréquemment Posées sur la Conversion PDF vers Word',
        'download_button': 'Télécharger le Fichier Word Converti',
        'language_selector': 'Langue',
        # Post-conversion messages
        'conversion_completed': 'Conversion Terminée! 🎉',
        'file_converted_successfully': 'a été converti avec succès au format Word.',
        'batch_conversion_completed': 'Conversion par Lots Terminée! 🎉',
        'files_converted_successfully': 'fichiers ont été convertis avec succès au format Word.',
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
        'only_pdf_accepted': 'Seuls les fichiers PDF sont acceptés',
        'file_too_large': 'La taille du fichier est trop grande. Maximum',
        'can_upload': 'MB peuvent être téléchargés.',
        'conversion_error': 'Une erreur s\'est produite pendant la conversion:',
        'batch_conversion_error': 'Une erreur s\'est produite pendant la conversion par lots:',
        'no_files_converted': 'Aucun fichier n\'a pu être converti',
        'max_files_exceeded': 'Maximum',
        'files_can_be_selected': 'fichiers peuvent être sélectionnés',
        'file_too_large_max': 'Taille de fichier trop grande (Max:',
        'mb_per_file': 'MB par fichier)',
        'conversion_error_for_file': 'Erreur de conversion',
        # Dynamic content
        'converting': 'Conversion en cours...',
        'converting_files': 'Conversion des fichiers...',
        'per_file': 'par fichier',
        # Other Tools section
        'other_tools_title': 'Autres Outils',
        'other_tools_subtitle': 'Plus d\'outils de conversion pour vos besoins',
        'pdf_tool_title': 'PDF vers JPG / PNG',
        'pdf_tool_desc': 'Convertir des fichiers PDF en images',
        'jpg_png_tool_title': 'Convertisseur JPG ⇄ PNG',
        'jpg_png_tool_desc': 'Convertir entre les formats JPG et PNG',
        'image_pdf_tool_title': 'Image vers PDF',
        'image_pdf_tool_desc': 'Convertir HEIC, PNG, JPG, WEBP, BMP vers PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'Convertir entre documents PDF et Word',
        'pdf_merge_tool_title': 'Fusionner Fichiers PDF',
        'pdf_merge_tool_desc': 'Combiner plusieurs fichiers PDF en un',
        'pdf_split_tool_title': 'Diviser Fichiers PDF',
        'pdf_split_tool_desc': 'Diviser PDF en plusieurs fichiers',
        'share_title': 'Partager ce convertisseur',
        'try_now': 'Essayez maintenant'
    },
    'ar': {
        'title': 'محول PDF إلى Word مجاني عبر الإنترنت - PDF DOCX | لا يتطلب تسجيل',
        'description': 'تحويل ملفات PDF إلى مستندات Word مجانًا عبر الإنترنت. تحويل سريع وآمن من PDF إلى Word مع الحفاظ على التنسيق المثالي. تحويل متعدد لملفات PDF إلى DOCX فورًا.',
        'main_heading': 'محول PDF إلى Word مجاني عبر الإنترنت',
        'subtitle': 'تحويل ملفات PDF إلى تنسيق Word DOCX فورًا - لا يتطلب تسجيل',
        'conversion_title': 'محول PDF إلى Word',
        'conversion_subtitle': 'تحويل ملفات PDF إلى تنسيق Word DOCX فورًا - لا يتطلب تسجيل',
        'upload_button': 'اختر PDF وحوّل إلى Word',
        'batch_upload_button': 'تحويل مجموعي إلى Word',
        'drag_drop': 'اسحب ملفات PDF هنا أو انقر للاختيار',
        'drag_drop_batch': 'اسحب عدة ملفات PDF هنا أو انقر للاختيار (التحويل المجموعي إلى Word)',
        'supported_formats': 'التنسيقات المدعومة: PDF',
        'max_size': 'الحد الأقصى لحجم الملف:',
        'max_files': 'الحد الأقصى للملفات:',
        'single_mode': 'PDF واحد إلى Word',
        'batch_mode': 'PDF مجموعي إلى Word',
        'feature1_title': '⚡ تحويل Word سريع البرق',
        'feature1_desc': 'حوّل ملفات PDF الخاصة بك إلى تنسيق Word عالي الجودة في ثوان مع محرك المعالجة المحسن لدينا',
        'feature2_title': '🔒 آمن وخاص 100%',
        'feature2_desc': 'تتم معالجة ملفاتك على خوادم آمنة مشفرة بـ SSL وحذفها تلقائيًا بعد التحويل للخصوصية الكاملة',
        'feature3_title': '💎 التنسيق محفوظ تمامًا',
        'feature3_desc': 'تنسيق النص الأصلي والتخطيط والهيكل محفوظة تمامًا خلال عملية التحويل إلى Word',
        'faq_title': 'الأسئلة الشائعة حول تحويل PDF إلى Word',
        'download_button': 'تحميل ملف Word المحول',
        'language_selector': 'اللغة',
        # Post-conversion messages
        'conversion_completed': 'التحويل مكتمل! 🎉',
        'file_converted_successfully': 'تم تحويله بنجاح إلى تنسيق Word.',
        'batch_conversion_completed': 'التحويل المجموعي مكتمل! 🎉',
        'files_converted_successfully': 'ملفات تم تحويلها بنجاح إلى تنسيق Word.',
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
        'only_pdf_accepted': 'فقط ملفات PDF مقبولة',
        'file_too_large': 'حجم الملف كبير جدًا. الحد الأقصى',
        'can_upload': 'ميجابايت يمكن رفعها.',
        'conversion_error': 'حدث خطأ أثناء التحويل:',
        'batch_conversion_error': 'حدث خطأ أثناء التحويل المجموعي:',
        'no_files_converted': 'لا يمكن تحويل أي ملفات',
        'max_files_exceeded': 'الحد الأقصى',
        'files_can_be_selected': 'ملفات يمكن اختيارها',
        'file_too_large_max': 'حجم الملف كبير جدًا (الحد الأقصى:',
        'mb_per_file': 'ميجابايت لكل ملف)',
        'conversion_error_for_file': 'خطأ في التحويل',
        # Dynamic content
        'converting': 'جاري التحويل...',
        'converting_files': 'جاري تحويل الملفات...',
        'per_file': 'لكل ملف',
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
        'pdf_merge_tool_desc': 'دمج عدة ملفات PDF في واحد',
        'pdf_split_tool_title': 'تقسيم ملفات PDF',
        'pdf_split_tool_desc': 'تقسيم PDF إلى عدة ملفات',
        'share_title': 'شارك هذا المحول',
        'try_now': 'جربه الآن'
    },
    'ru': {
        'title': 'Бесплатный Конвертер PDF в Word Онлайн - PDF DOCX | Без Регистрации',
        'description': 'Конвертируйте PDF файлы в документы Word бесплатно онлайн. Быстрая, безопасная конвертация PDF в Word с идеальным сохранением форматирования. Пакетная конвертация нескольких PDF в DOCX мгновенно.',
        'main_heading': 'Бесплатный Онлайн Конвертер PDF в Word',
        'subtitle': 'Конвертируйте PDF файлы в формат Word DOCX мгновенно - Регистрация не требуется',
        'conversion_title': 'Конвертер PDF в Word',
        'conversion_subtitle': 'Конвертируйте PDF файлы в формат Word DOCX мгновенно - Регистрация не требуется',
        'upload_button': 'Выбрать PDF и Конвертировать в Word',
        'batch_upload_button': 'Пакетная Конвертация в Word',
        'drag_drop': 'Перетащите PDF файлы сюда или нажмите для выбора',
        'drag_drop_batch': 'Перетащите несколько PDF сюда или нажмите для выбора (Пакетная Конвертация в Word)',
        'supported_formats': 'Поддерживаемые форматы: PDF',
        'max_size': 'Максимальный размер файла:',
        'max_files': 'Максимум файлов:',
        'single_mode': 'Один PDF в Word',
        'batch_mode': 'Пакет PDF в Word',
        'feature1_title': '⚡ Молниеносная Конвертация в Word',
        'feature1_desc': 'Конвертируйте ваши PDF файлы в высококачественный формат Word за секунды с нашим оптимизированным движком обработки',
        'feature2_title': '🔒 100% Безопасно и Приватно',
        'feature2_desc': 'Ваши файлы обрабатываются на безопасных серверах с SSL шифрованием и автоматически удаляются после конвертации для полной конфиденциальности',
        'feature3_title': '💎 Идеально Сохраненное Форматирование',
        'feature3_desc': 'Оригинальное форматирование текста, макет и структура идеально сохраняются во время процесса конвертации в Word',
        'faq_title': 'Часто Задаваемые Вопросы о Конвертации PDF в Word',
        'download_button': 'Скачать Конвертированный Word Файл',
        'language_selector': 'Язык',
        # Post-conversion messages
        'conversion_completed': 'Конвертация Завершена! 🎉',
        'file_converted_successfully': 'был успешно конвертирован в формат Word.',
        'batch_conversion_completed': 'Пакетная Конвертация Завершена! 🎉',
        'files_converted_successfully': 'файлов было успешно конвертировано в формат Word.',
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
        'only_pdf_accepted': 'Принимаются только PDF файлы',
        'file_too_large': 'Размер файла слишком большой. Максимум',
        'can_upload': 'МБ можно загрузить.',
        'conversion_error': 'Произошла ошибка во время конвертации:',
        'batch_conversion_error': 'Произошла ошибка во время пакетной конвертации:',
        'no_files_converted': 'Не удалось конвертировать файлы',
        'max_files_exceeded': 'Максимум',
        'files_can_be_selected': 'файлов можно выбрать',
        'file_too_large_max': 'Размер файла слишком большой (Макс:',
        'mb_per_file': 'МБ на файл)',
        'conversion_error_for_file': 'Ошибка конвертации',
        # Dynamic content
        'converting': 'Конвертирую...',
        'converting_files': 'Конвертирую файлы...',
        'per_file': 'на файл',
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
        'title': '免费在线PDF转Word转换器 - PDF DOCX | 无需注册',
        'description': '免费在线将PDF文件转换为Word文档。快速、安全的PDF转Word转换，完美保留格式。批量转换多个PDF为DOCX格式。',
        'main_heading': '免费在线PDF转Word转换器',
        'subtitle': '即时将PDF文件转换为Word DOCX格式 - 无需注册',
        'conversion_title': 'PDF转Word转换器',
        'conversion_subtitle': '即时将PDF文件转换为Word DOCX格式 - 无需注册',
        'upload_button': '选择PDF并转换为Word',
        'batch_upload_button': '批量转换为Word',
        'drag_drop': '将PDF文件拖拽到此处或点击选择',
        'drag_drop_batch': '将多个PDF拖拽到此处或点击选择（批量Word转换）',
        'supported_formats': '支持格式：PDF',
        'max_size': '最大文件大小：',
        'max_files': '最大文件数：',
        'single_mode': '单个PDF转Word',
        'batch_mode': '批量PDF转Word',
        'feature1_title': '⚡ 闪电般快速Word转换',
        'feature1_desc': '使用我们优化的处理引擎，在几秒钟内将您的PDF文件转换为高质量的Word格式',
        'feature2_title': '🔒 100%安全私密',
        'feature2_desc': '您的文件在安全的SSL加密服务器上处理，转换后自动删除以确保完全隐私',
        'feature3_title': '💎 完美保留格式',
        'feature3_desc': '在转换为Word的过程中，原始文本格式、布局和结构得到完美保留',
        'faq_title': '关于PDF转Word转换的常见问题',
        'download_button': '下载转换后的Word文件',
        'language_selector': '语言',
        # Post-conversion messages
        'conversion_completed': '转换完成！🎉',
        'file_converted_successfully': '已成功转换为Word格式。',
        'batch_conversion_completed': '批量转换完成！🎉',
        'files_converted_successfully': '个文件已成功转换为Word格式。',
        'total_size': '总大小：',
        'new_conversion': '新转换',
        'download_zip': '下载ZIP文件',
        'converted_files': '转换后的文件：',
        'selected_file': '选择的文件：',
        'selected_files': '选择的文件：',
        'files': '个文件',
        # Error messages
        'please_select_file': '请选择文件',
        'no_file_selected': '未选择文件',
        'only_pdf_accepted': '只接受PDF文件',
        'file_too_large': '文件大小过大。最大',
        'can_upload': 'MB可以上传。',
        'conversion_error': '转换过程中发生错误：',
        'batch_conversion_error': '批量转换过程中发生错误：',
        'no_files_converted': '没有文件可以转换',
        'max_files_exceeded': '最多',
        'files_can_be_selected': '个文件可以选择',
        'file_too_large_max': '文件大小过大（最大：',
        'mb_per_file': 'MB每个文件）',
        'conversion_error_for_file': '转换错误',
        # Dynamic content
        'converting': '转换中...',
        'converting_files': '转换文件中...',
        'per_file': '每个文件',
        # Other Tools section
        'other_tools_title': '其他工具',
        'other_tools_subtitle': '更多满足您需求的转换工具',
        'pdf_tool_title': 'PDF转JPG / PNG',
        'pdf_tool_desc': '将PDF文件转换为图片',
        'jpg_png_tool_title': 'JPG ⇄ PNG转换器',
        'jpg_png_tool_desc': '在JPG和PNG格式之间转换',
        'image_pdf_tool_title': '图片转PDF',
        'image_pdf_tool_desc': '将HEIC、PNG、JPG、WEBP、BMP转换为PDF',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': '在PDF和Word文档之间转换',
        'pdf_merge_tool_title': '合并PDF文件',
        'pdf_merge_tool_desc': '将多个PDF文件合并为一个',
        'pdf_split_tool_title': '拆分PDF文件',
        'pdf_split_tool_desc': '将PDF拆分为多个文件',
        'share_title': '分享此转换器',
        'try_now': '立即试用'
    },
    'hi': {
        'title': 'मुफ्त ऑनलाइन PDF से Word कन्वर्टर - PDF DOCX | पंजीकरण की आवश्यकता नहीं',
        'description': 'PDF फाइलों को मुफ्त में ऑनलाइन Word दस्तावेजों में परिवर्तित करें। तेज़, सुरक्षित PDF-से-Word रूपांतरण के साथ परफेक्ट फॉर्मेटिंग संरक्षण। तुरंत कई PDFs को DOCX में बैच कन्वर्ट करें।',
        'main_heading': 'मुफ्त ऑनलाइन PDF से Word कन्वर्टर',
        'subtitle': 'PDF फाइलों को तुरंत Word DOCX फॉर्मेट में कन्वर्ट करें - पंजीकरण की आवश्यकता नहीं',
        'conversion_title': 'PDF से Word कन्वर्टर',
        'conversion_subtitle': 'PDF फाइलों को तुरंत Word DOCX फॉर्मेट में कन्वर्ट करें - पंजीकरण की आवश्यकता नहीं',
        'upload_button': 'PDF चुनें और Word में कन्वर्ट करें',
        'batch_upload_button': 'बैच Word कन्वर्टर',
        'drag_drop': 'PDF फाइलों को यहाँ खींचें या चुनने के लिए क्लिक करें',
        'drag_drop_batch': 'कई PDFs को यहाँ खींचें या चुनने के लिए क्लिक करें (बैच Word कन्वर्जन)',
        'supported_formats': 'समर्थित फॉर्मेट: PDF',
        'max_size': 'अधिकतम फाइल साइज:',
        'max_files': 'अधिकतम फाइलें:',
        'single_mode': 'एकल PDF से Word',
        'batch_mode': 'बैच PDF से Word',
        'feature1_title': '⚡ बिजली तेज़ Word कन्वर्जन',
        'feature1_desc': 'हमारे अनुकूलित प्रोसेसिंग इंजन के साथ अपनी PDF फाइलों को सेकंडों में उच्च गुणवत्ता वाले Word फॉर्मेट में कन्वर्ट करें',
        'feature2_title': '🔒 100% सुरक्षित और निजी',
        'feature2_desc': 'आपकी फाइलें सुरक्षित SSL एन्क्रिप्टेड सर्वर पर प्रोसेस होती हैं और पूर्ण गोपनीयता के लिए कन्वर्जन के बाद स्वचालित रूप से हटा दी जाती हैं',
        'feature3_title': '💎 परफेक्ट फॉर्मेटिंग संरक्षित',
        'feature3_desc': 'मूल टेक्स्ट फॉर्मेटिंग, लेआउट और संरचना Word में रूपांतरण प्रक्रिया के दौरान पूर्ण रूप से संरक्षित रहती है',
        'faq_title': 'PDF से Word कन्वर्जन के बारे में अक्सर पूछे जाने वाले प्रश्न',
        'download_button': 'कन्वर्ट की गई Word फाइल डाउनलोड करें',
        'language_selector': 'भाषा',
        # Post-conversion messages
        'conversion_completed': 'कन्वर्जन पूरा हुआ! 🎉',
        'file_converted_successfully': 'सफलतापूर्वक Word फॉर्मेट में कन्वर्ट हो गई है।',
        'batch_conversion_completed': 'बैच कन्वर्जन पूरा हुआ! 🎉',
        'files_converted_successfully': 'फाइलें सफलतापूर्वक Word फॉर्मेट में कन्वर्ट हो गई हैं।',
        'total_size': 'कुल साइज:',
        'new_conversion': 'नया कन्वर्जन',
        'download_zip': 'ZIP फाइल डाउनलोड करें',
        'converted_files': 'कन्वर्ट की गई फाइलें:',
        'selected_file': 'चुनी गई फाइल:',
        'selected_files': 'चुनी गई फाइलें:',
        'files': 'फाइलें',
        # Error messages
        'please_select_file': 'कृपया एक फाइल चुनें',
        'no_file_selected': 'कोई फाइल चुनी नहीं गई',
        'only_pdf_accepted': 'केवल PDF फाइलें स्वीकार की जाती हैं',
        'file_too_large': 'फाइल का साइज बहुत बड़ा है। अधिकतम',
        'can_upload': 'MB अपलोड की जा सकती है।',
        'conversion_error': 'कन्वर्जन के दौरान एक त्रुटि हुई:',
        'batch_conversion_error': 'बैच कन्वर्जन के दौरान एक त्रुटि हुई:',
        'no_files_converted': 'कोई फाइल कन्वर्ट नहीं हो सकी',
        'max_files_exceeded': 'अधिकतम',
        'files_can_be_selected': 'फाइलें चुनी जा सकती हैं',
        'file_too_large_max': 'फाइल साइज बहुत बड़ा (अधिकतम:',
        'mb_per_file': 'MB प्रति फाइल)',
        'conversion_error_for_file': 'कन्वर्जन त्रुटि',
        # Dynamic content
        'converting': 'कन्वर्ट कर रहे हैं...',
        'converting_files': 'फाइलें कन्वर्ट कर रहे हैं...',
        'per_file': 'प्रति फाइल',
        # Other Tools section
        'other_tools_title': 'अन्य उपकरण',
        'other_tools_subtitle': 'आपकी आवश्यकताओं के लिए और अधिक कन्वर्जन उपकरण',
        'pdf_tool_title': 'PDF से JPG / PNG',
        'pdf_tool_desc': 'PDF फाइलों को छवियों में कन्वर्ट करें',
        'jpg_png_tool_title': 'JPG ⇄ PNG कन्वर्टर',
        'jpg_png_tool_desc': 'JPG और PNG फॉर्मेट के बीच कन्वर्ट करें',
        'image_pdf_tool_title': 'छवि से PDF',
        'image_pdf_tool_desc': 'HEIC, PNG, JPG, WEBP, BMP को PDF में कन्वर्ट करें',
        'pdf_word_tool_title': 'PDF ⇄ Word',
        'pdf_word_tool_desc': 'PDF और Word दस्तावेजों के बीच कन्वर्ट करें',
        'pdf_merge_tool_title': 'PDF फाइलें मर्ज करें',
        'pdf_merge_tool_desc': 'कई PDF फाइलों को एक में मिलाएं',
        'pdf_split_tool_title': 'PDF फाइलें विभाजित करें',
        'pdf_split_tool_desc': 'PDF को कई फाइलों में विभाजित करें',
        'share_title': 'इस कन्वर्टर को साझा करें',
        'try_now': 'अब आज़माएं'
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
            'question': 'How to convert PDF to Word documents online for free?',
            'answer': 'Converting PDF to Word is simple: 1) Select your PDF files using our drag-and-drop interface 2) Choose single or batch conversion mode 3) Click convert and download your Word document instantly. No registration required, completely free with no watermarks.'
        },
        {
            'question': 'Is this PDF to Word converter safe and secure?',
            'answer': 'Yes, our online PDF to Word converter uses 256-bit SSL encryption to protect your files. All uploaded PDFs are automatically deleted from our servers within 1 hour. We never store, share, or access your files. Your privacy and data security are our top priorities.'
        },
        {
            'question': 'What PDF formats can I convert to Word?',
            'answer': 'Our converter supports all standard PDF files including text-based PDFs, scanned documents, and image-based PDFs. You can convert single PDFs or batch convert multiple files to Word in one go. All text formatting and layout are preserved in the Word output.'
        },
        {
            'question': 'Can I convert multiple PDFs to Word at once (batch conversion)?',
            'answer': 'Yes! Our batch PDF to Word converter allows you to select and convert up to 20 PDFs simultaneously. Simply switch to "Batch Mode", select multiple files, and get individual Word documents zipped together for easy download.'
        },
        {
            'question': 'What is the file size limit for PDF to Word conversion?',
            'answer': 'You can upload PDF files up to 50 MB each for Word conversion. This supports most standard documents and reports. For larger files, we recommend splitting your PDF first or using our batch conversion feature for multiple smaller files.'
        },
        {
            'question': 'Do I need to install software or create an account?',
            'answer': 'No installation or registration required! Our PDF to Word converter works entirely in your web browser. Simply visit our website, upload your PDFs, and convert to Word instantly. Works on Windows, Mac, Linux, iOS, and Android devices.'
        }
    ],
    'tr': [
        {
            'question': 'PDF dosyalarını ücretsiz Word\'e nasıl çeviririm?',
            'answer': 'PDF Word dönüştürme çok basit: 1) Sürükle-bırak arayüzümüzle PDF dosyalarınızı seçin 2) Tekli veya toplu dönüştürme modunu seçin 3) Dönüştür\'e tıklayın ve Word belgenizi anında indirin. Kayıt gerekmez, tamamen ücretsiz ve filigran yok.'
        },
        {
            'question': 'Bu PDF Word dönüştürücü güvenli mi?',
            'answer': 'Evet, online PDF Word dönüştürücümüz dosyalarınızı korumak için 256-bit SSL şifreleme kullanır. Yüklenen tüm PDF\'ler 1 saat içinde sunucularımızdan otomatik silinir. Dosyalarınızı asla saklamaz, paylaşmaz veya erişmeyiz. Gizliliğiniz ve veri güvenliğiniz önceliğimizdir.'
        },
        {
            'question': 'Hangi PDF formatlarını Word\'e çevirebilirim?',
            'answer': 'Dönüştürücümüz metin tabanlı PDF\'ler, taranmış belgeler ve görüntü tabanlı PDF\'ler dahil tüm standart PDF dosyalarını destekler. Tek PDF veya toplu dönüştürme ile birden fazla dosyayı Word\'e çevirebilirsiniz. Tüm metin formatı ve düzen Word çıktısında korunur.'
        },
        {
            'question': 'Birden fazla PDF\'i aynı anda Word\'e çevirebilir miyim?',
            'answer': 'Evet! Toplu PDF Word dönüştürücümüz aynı anda 20\'ye kadar PDF seçip dönüştürmenize izin verir. "Toplu Mod"a geçin, birden fazla dosya seçin ve zip halinde ayrı Word belgeleri alın.'
        },
        {
            'question': 'PDF Word dönüştürme için dosya boyutu sınırı nedir?',
            'answer': 'Word dönüştürme için her PDF 50 MB\'a kadar olabilir. Bu çoğu standart belge ve raporu destekler. Daha büyük dosyalar için önce PDF\'nizi bölmenizi veya toplu dönüştürme özelliğimizi kullanmanızı öneriyoruz.'
        },
        {
            'question': 'Yazılım yüklemem veya hesap oluşturmam gerekiyor mu?',
            'answer': 'Kurulum veya kayıt gerekmez! PDF Word dönüştürücümüz tamamen web tarayıcınızda çalışır. Web sitemizi ziyaret edin, PDF\'lerinizi yükleyin ve anında Word\'e çevirin. Windows, Mac, Linux, iOS ve Android cihazlarda çalışır.'
        }
    ],
    'es': [
        {
            'question': '¿Cómo convertir PDF a documentos Word online gratis?',
            'answer': 'Convertir PDF a Word es simple: 1) Selecciona tus archivos PDF usando nuestra interfaz de arrastrar y soltar 2) Elige modo de conversión individual o por lotes 3) Haz clic en convertir y descarga tu documento Word instantáneamente. Sin registro requerido, completamente gratis sin marcas de agua.'
        },
        {
            'question': '¿Es seguro este convertidor de PDF a Word?',
            'answer': 'Sí, nuestro convertidor online de PDF a Word usa encriptación SSL de 256 bits para proteger tus archivos. Todos los PDFs subidos se eliminan automáticamente de nuestros servidores en 1 hora. Nunca almacenamos, compartimos o accedemos a tus archivos. Tu privacidad y seguridad de datos son nuestras principales prioridades.'
        },
        {
            'question': '¿Qué formatos PDF puedo convertir a Word?',
            'answer': 'Nuestro convertidor soporta todos los archivos PDF estándar incluyendo PDFs basados en texto, documentos escaneados y PDFs basados en imágenes. Puedes convertir PDFs individuales o convertir múltiples archivos a Word de una vez. Todo el formato de texto y diseño se preserva en la salida de Word.'
        },
        {
            'question': '¿Puedo convertir múltiples PDFs a Word a la vez (conversión por lotes)?',
            'answer': '¡Sí! Nuestro convertidor por lotes de PDF a Word te permite seleccionar y convertir hasta 20 PDFs simultáneamente. Simplemente cambia a "Modo por Lotes", selecciona múltiples archivos y obtén documentos Word individuales comprimidos juntos para fácil descarga.'
        },
        {
            'question': '¿Cuál es el límite de tamaño de archivo para conversión PDF a Word?',
            'answer': 'Puedes subir archivos PDF de hasta 50 MB cada uno para conversión a Word. Esto soporta la mayoría de documentos estándar y reportes. Para archivos más grandes, recomendamos dividir tu PDF primero o usar nuestra función de conversión por lotes para múltiples archivos más pequeños.'
        },
        {
            'question': '¿Necesito instalar software o crear una cuenta?',
            'answer': '¡No se requiere instalación o registro! Nuestro convertidor de PDF a Word funciona completamente en tu navegador web. Simplemente visita nuestro sitio web, sube tus PDFs y convierte a Word instantáneamente. Funciona en dispositivos Windows, Mac, Linux, iOS y Android.'
        }
    ],
    'de': [
        {
            'question': 'Wie kann ich PDF-Dateien kostenlos online in Word-Dokumente konvertieren?',
            'answer': 'PDF in Word zu konvertieren ist einfach: 1) Wählen Sie Ihre PDF-Dateien mit unserem Drag-and-Drop-Interface 2) Wählen Sie Einzel- oder Stapel-Konvertierungsmodus 3) Klicken Sie auf Konvertieren und laden Sie Ihr Word-Dokument sofort herunter. Keine Registrierung erforderlich, völlig kostenlos ohne Wasserzeichen.'
        },
        {
            'question': 'Ist dieser PDF zu Word Konverter sicher?',
            'answer': 'Ja, unser Online-PDF-zu-Word-Konverter verwendet 256-Bit-SSL-Verschlüsselung zum Schutz Ihrer Dateien. Alle hochgeladenen PDFs werden automatisch innerhalb von 1 Stunde von unseren Servern gelöscht. Wir speichern, teilen oder greifen niemals auf Ihre Dateien zu. Ihre Privatsphäre und Datensicherheit haben höchste Priorität.'
        },
        {
            'question': 'Welche PDF-Formate kann ich zu Word konvertieren?',
            'answer': 'Unser Konverter unterstützt alle Standard-PDF-Dateien einschließlich textbasierter PDFs, gescannter Dokumente und bildbasierter PDFs. Sie können einzelne PDFs konvertieren oder mehrere Dateien auf einmal zu Word konvertieren. Alle Textformatierungen und Layouts bleiben in der Word-Ausgabe erhalten.'
        },
        {
            'question': 'Kann ich mehrere PDFs gleichzeitig zu Word konvertieren (Stapel-Konvertierung)?',
            'answer': 'Ja! Unser Stapel-PDF-zu-Word-Konverter ermöglicht es Ihnen, bis zu 20 PDFs gleichzeitig auszuwählen und zu konvertieren. Wechseln Sie einfach zum "Stapel-Modus", wählen Sie mehrere Dateien aus und erhalten Sie einzelne Word-Dokumente zusammen komprimiert für einfachen Download.'
        },
        {
            'question': 'Was ist das Dateigrößenlimit für PDF zu Word Konvertierung?',
            'answer': 'Sie können PDF-Dateien von bis zu 50 MB für Word-Konvertierung hochladen. Dies unterstützt die meisten Standard-Dokumente und Berichte. Für größere Dateien empfehlen wir, Ihr PDF zuerst zu teilen oder unsere Stapel-Konvertierungsfunktion für mehrere kleinere Dateien zu verwenden.'
        },
        {
            'question': 'Muss ich Software installieren oder ein Konto erstellen?',
            'answer': 'Keine Installation oder Registrierung erforderlich! Unser PDF-zu-Word-Konverter funktioniert vollständig in Ihrem Webbrowser. Besuchen Sie einfach unsere Website, laden Sie Ihre PDFs hoch und konvertieren Sie sofort zu Word. Funktioniert auf Windows-, Mac-, Linux-, iOS- und Android-Geräten.'
        }
    ],
    'fr': [
        {
            'question': 'Comment convertir PDF en documents Word en ligne gratuitement?',
            'answer': 'Convertir PDF en Word est simple: 1) Sélectionnez vos fichiers PDF en utilisant notre interface glisser-déposer 2) Choisissez le mode de conversion unique ou par lots 3) Cliquez sur convertir et téléchargez votre document Word instantanément. Aucune inscription requise, complètement gratuit sans filigrane.'
        },
        {
            'question': 'Ce convertisseur PDF vers Word est-il sûr et sécurisé?',
            'answer': 'Oui, notre convertisseur en ligne PDF vers Word utilise un cryptage SSL 256 bits pour protéger vos fichiers. Tous les PDFs téléchargés sont automatiquement supprimés de nos serveurs dans 1 heure. Nous ne stockons, partageons ou accédons jamais à vos fichiers. Votre confidentialité et sécurité des données sont nos priorités principales.'
        },
        {
            'question': 'Quels formats PDF puis-je convertir en Word?',
            'answer': 'Notre convertisseur supporte tous les fichiers PDF standard y compris les PDFs basés sur texte, documents scannés et PDFs basés sur images. Vous pouvez convertir des PDFs uniques ou convertir plusieurs fichiers en Word d\'un coup. Tout le formatage de texte et la mise en page sont préservés dans la sortie Word.'
        },
        {
            'question': 'Puis-je convertir plusieurs PDFs en Word en une fois (conversion par lots)?',
            'answer': 'Oui! Notre convertisseur par lots PDF vers Word vous permet de sélectionner et convertir jusqu\'à 20 PDFs simultanément. Basculez simplement vers "Mode par Lots", sélectionnez plusieurs fichiers et obtenez des documents Word individuels compressés ensemble pour un téléchargement facile.'
        },
        {
            'question': 'Quelle est la limite de taille de fichier pour la conversion PDF vers Word?',
            'answer': 'Vous pouvez télécharger des fichiers PDF jusqu\'à 50 MB chacun pour la conversion Word. Ceci supporte la plupart des documents standard et rapports. Pour des fichiers plus grands, nous recommandons de diviser votre PDF d\'abord ou d\'utiliser notre fonction de conversion par lots pour plusieurs fichiers plus petits.'
        },
        {
            'question': 'Dois-je installer un logiciel ou créer un compte?',
            'answer': 'Aucune installation ou inscription requise! Notre convertisseur PDF vers Word fonctionne entièrement dans votre navigateur web. Visitez simplement notre site web, téléchargez vos PDFs et convertissez en Word instantanément. Fonctionne sur les appareils Windows, Mac, Linux, iOS et Android.'
        }
    ],
    'ar': [
        {
            'question': 'كيفية تحويل PDF إلى مستندات Word مجانًا عبر الإنترنت؟',
            'answer': 'تحويل PDF إلى Word بسيط: 1) اختر ملفات PDF الخاصة بك باستخدام واجهة السحب والإفلات 2) اختر وضع التحويل الفردي أو المجموعي 3) انقر على تحويل وحمل مستند Word الخاص بك فورًا. لا يتطلب تسجيل، مجاني تمامًا بدون علامات مائية.'
        },
        {
            'question': 'هل محول PDF إلى Word هذا آمن ومأمون؟',
            'answer': 'نعم، محول PDF إلى Word الخاص بنا عبر الإنترنت يستخدم تشفير SSL 256 بت لحماية ملفاتك. جميع ملفات PDF المرفوعة تُحذف تلقائيًا من خوادمنا خلال ساعة واحدة. نحن لا نخزن أو نشارك أو نصل إلى ملفاتك أبدًا. خصوصيتك وأمان بياناتك هما أولوياتنا القصوى.'
        },
        {
            'question': 'ما تنسيقات PDF التي يمكنني تحويلها إلى Word؟',
            'answer': 'محولنا يدعم جميع ملفات PDF القياسية بما في ذلك ملفات PDF النصية والمستندات الممسوحة ضوئيًا وملفات PDF المبنية على الصور. يمكنك تحويل ملفات PDF فردية أو تحويل ملفات متعددة إلى Word دفعة واحدة. جميع تنسيقات النص والتخطيط محفوظة في مخرجات Word.'
        },
        {
            'question': 'هل يمكنني تحويل عدة ملفات PDF إلى Word مرة واحدة (التحويل المجموعي)؟',
            'answer': 'نعم! محول PDF إلى Word المجموعي الخاص بنا يسمح لك بتحديد وتحويل حتى 20 ملف PDF في آن واحد. ببساطة انتقل إلى "الوضع المجموعي"، حدد ملفات متعددة، واحصل على مستندات Word فردية مضغوطة معًا للتحميل السهل.'
        },
        {
            'question': 'ما هو حد حجم الملف لتحويل PDF إلى Word؟',
            'answer': 'يمكنك رفع ملفات PDF تصل إلى 50 ميجابايت لكل ملف للتحويل إلى Word. هذا يدعم معظم المستندات والتقارير القياسية. للملفات الأكبر، نوصي بتقسيم ملف PDF الخاص بك أولاً أو استخدام ميزة التحويل المجموعي لملفات أصغر متعددة.'
        },
        {
            'question': 'هل أحتاج إلى تثبيت برنامج أو إنشاء حساب؟',
            'answer': 'لا يتطلب تثبيت أو تسجيل! محول PDF إلى Word الخاص بنا يعمل بالكامل في متصفح الويب الخاص بك. ببساطة زر موقعنا، ارفع ملفات PDF الخاصة بك، وحوّل إلى Word فورًا. يعمل على أجهزة Windows وMac وLinux وiOS وAndroid.'
        }
    ],
    'ru': [
        {
            'question': 'Как бесплатно конвертировать PDF в документы Word онлайн?',
            'answer': 'Конвертировать PDF в Word просто: 1) Выберите ваши PDF файлы используя наш интерфейс перетаскивания 2) Выберите режим одиночной или пакетной конвертации 3) Нажмите конвертировать и скачайте ваш Word документ мгновенно. Регистрация не требуется, полностью бесплатно без водяных знаков.'
        },
        {
            'question': 'Безопасен ли этот конвертер PDF в Word?',
            'answer': 'Да, наш онлайн конвертер PDF в Word использует 256-битное SSL шифрование для защиты ваших файлов. Все загруженные PDF автоматически удаляются с наших серверов в течение 1 часа. Мы никогда не храним, не делимся и не получаем доступ к вашим файлам. Ваша конфиденциальность и безопасность данных - наши главные приоритеты.'
        },
        {
            'question': 'Какие форматы PDF я могу конвертировать в Word?',
            'answer': 'Наш конвертер поддерживает все стандартные PDF файлы включая текстовые PDF, отсканированные документы и PDF на основе изображений. Вы можете конвертировать отдельные PDF или пакетно конвертировать несколько файлов в Word за один раз. Все форматирование текста и макет сохраняются в выводе Word.'
        },
        {
            'question': 'Могу ли я конвертировать несколько PDF в Word сразу (пакетная конвертация)?',
            'answer': 'Да! Наш пакетный конвертер PDF в Word позволяет вам выбирать и конвертировать до 20 PDF одновременно. Просто переключитесь в "Пакетный режим", выберите несколько файлов и получите отдельные Word документы сжатые вместе для легкого скачивания.'
        },
        {
            'question': 'Какой лимит размера файла для конвертации PDF в Word?',
            'answer': 'Вы можете загружать PDF файлы до 50 МБ каждый для конвертации в Word. Это поддерживает большинство стандартных документов и отчетов. Для больших файлов мы рекомендуем сначала разделить ваш PDF или использовать нашу функцию пакетной конвертации для нескольких меньших файлов.'
        },
        {
            'question': 'Нужно ли мне устанавливать программное обеспечение или создавать аккаунт?',
            'answer': 'Установка или регистрация не требуется! Наш конвертер PDF в Word работает полностью в вашем веб-браузере. Просто посетите наш сайт, загрузите ваши PDF и конвертируйте в Word мгновенно. Работает на устройствах Windows, Mac, Linux, iOS и Android.'
        }
    ],
    'zh': [
        {
            'question': '如何免费在线将PDF转换为Word文档？',
            'answer': '将PDF转换为Word很简单：1）使用我们的拖放界面选择您的PDF文件 2）选择单个或批量转换模式 3）点击转换并立即下载您的Word文档。无需注册，完全免费无水印。'
        },
        {
            'question': '这个PDF转Word转换器安全可靠吗？',
            'answer': '是的，我们的在线PDF转Word转换器使用256位SSL加密来保护您的文件。所有上传的PDF在1小时内自动从我们的服务器删除。我们从不存储、分享或访问您的文件。您的隐私和数据安全是我们的首要任务。'
        },
        {
            'question': '我可以将哪些PDF格式转换为Word？',
            'answer': '我们的转换器支持所有标准PDF文件，包括基于文本的PDF、扫描文档和基于图像的PDF。您可以转换单个PDF或一次性批量转换多个文件为Word。所有文本格式和布局在Word输出中得到保留。'
        },
        {
            'question': '我可以一次将多个PDF转换为Word吗（批量转换）？',
            'answer': '可以！我们的批量PDF转Word转换器允许您同时选择和转换多达20个PDF。只需切换到"批量模式"，选择多个文件，并获得压缩在一起的单独Word文档以便轻松下载。'
        },
        {
            'question': 'PDF转Word转换的文件大小限制是多少？',
            'answer': '您可以上传每个最大50MB的PDF文件进行Word转换。这支持大多数标准文档和报告。对于更大的文件，我们建议首先拆分您的PDF或使用我们的批量转换功能处理多个较小文件。'
        },
        {
            'question': '我需要安装软件或创建账户吗？',
            'answer': '无需安装或注册！我们的PDF转Word转换器完全在您的网页浏览器中工作。只需访问我们的网站，上传您的PDF，立即转换为Word。适用于Windows、Mac、Linux、iOS和Android设备。'
        }
    ],
    'hi': [
        {
            'question': 'PDF को Word दस्तावेजों में मुफ्त में ऑनलाइन कैसे कन्वर्ट करें?',
            'answer': 'PDF को Word में कन्वर्ट करना सरल है: 1) हमारे ड्रैग-एंड-ड्रॉप इंटरफेस का उपयोग करके अपनी PDF फाइलें चुनें 2) सिंगल या बैच कन्वर्जन मोड चुनें 3) कन्वर्ट पर क्लिक करें और अपना Word दस्तावेज तुरंत डाउनलोड करें। पंजीकरण की आवश्यकता नहीं, पूरी तरह से मुफ्त बिना वॉटरमार्क के।'
        },
        {
            'question': 'क्या यह PDF से Word कन्वर्टर सुरक्षित है?',
            'answer': 'हाँ, हमारा ऑनलाइन PDF से Word कन्वर्टर आपकी फाइलों की सुरक्षा के लिए 256-बिट SSL एन्क्रिप्शन का उपयोग करता है। सभी अपलोड की गई PDFs 1 घंटे के भीतर हमारे सर्वर से स्वचालित रूप से हटा दी जाती हैं। हम कभी भी आपकी फाइलों को स्टोर, शेयर या एक्सेस नहीं करते। आपकी गोपनीयता और डेटा सुरक्षा हमारी शीर्ष प्राथमिकताएं हैं।'
        },
        {
            'question': 'मैं कौन से PDF फॉर्मेट को Word में कन्वर्ट कर सकता हूं?',
            'answer': 'हमारा कन्वर्टर सभी मानक PDF फाइलों का समर्थन करता है जिसमें टेक्स्ट-आधारित PDFs, स्कैन किए गए दस्तावेज और इमेज-आधारित PDFs शामिल हैं। आप सिंगल PDFs कन्वर्ट कर सकते हैं या एक साथ कई फाइलों को Word में बैच कन्वर्ट कर सकते हैं। सभी टेक्स्ट फॉर्मेटिंग और लेआउट Word आउटपुट में संरक्षित रहते हैं।'
        },
        {
            'question': 'क्या मैं एक साथ कई PDFs को Word में कन्वर्ट कर सकता हूं (बैच कन्वर्जन)?',
            'answer': 'हाँ! हमारा बैच PDF से Word कन्वर्टर आपको एक साथ 20 तक PDFs चुनने और कन्वर्ट करने की अनुमति देता है। बस "बैच मोड" पर स्विच करें, कई फाइलें चुनें, और आसान डाउनलोड के लिए एक साथ ज़िप किए गए अलग Word दस्तावेज प्राप्त करें।'
        },
        {
            'question': 'PDF से Word कन्वर्जन के लिए फाइल साइज़ की सीमा क्या है?',
            'answer': 'आप Word कन्वर्जन के लिए प्रत्येक 50 MB तक की PDF फाइलें अपलोड कर सकते हैं। यह अधिकांश मानक दस्तावेजों और रिपोर्टों का समर्थन करता है। बड़ी फाइलों के लिए, हम पहले आपकी PDF को विभाजित करने या कई छोटी फाइलों के लिए हमारी बैच कन्वर्जन सुविधा का उपयोग करने की सलाह देते हैं।'
        },
        {
            'question': 'क्या मुझे सॉफ्टवेयर इंस्टॉल करने या खाता बनाने की आवश्यकता है?',
            'answer': 'कोई इंस्टॉलेशन या पंजीकरण की आवश्यकता नहीं! हमारा PDF से Word कन्वर्टर पूरी तरह से आपके वेब ब्राउज़र में काम करता है। बस हमारी वेबसाइट पर जाएं, अपनी PDFs अपलोड करें, और तुरंत Word में कन्वर्ट करें। Windows, Mac, Linux, iOS और Android डिवाइसेस पर काम करता है।'
        }
    ]
}

app = Flask(__name__)
app.secret_key = 'dijita-pdf-word-converter-2025-secret-key'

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

ALLOWED_EXTENSIONS_PDF = {'pdf'}

# Default configuration
DEFAULT_CONFIG = {
    "max_upload_size_mb": 200,
    "delete_after_minutes": 60,
    "ads_code": "",
    "success_message": "🎉 Dosyanız başarıyla Word formatına dönüştürüldü! Artık indirebilirsiniz."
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
    "seo_title": "PDF to Word Converter - Free Online Tool",
    "seo_description": "Convert your PDF files to Word DOCX format quickly and securely. Completely free with no quality loss.",
    "google_analytics_id": "",
    "google_search_console_id": "",
    "enable_hreflang": True,
    "language_meta_descriptions": {
        "en": "Convert PDF files to Word documents online free. Fast, secure PDF-to-Word conversion with perfect formatting preservation. Batch convert multiple PDFs to DOCX instantly.",
        "tr": "PDF dosyalarını ücretsiz Word belgelerine dönüştürün. Hızlı, güvenli PDF-Word çevirici, mükemmel format koruması. Toplu PDF Word dönüştürme işlemi."
    },
    "language_titles": {
        "en": "Free PDF to Word Converter Online - PDF DOCX | No Sign-up Required",
        "tr": "Ücretsiz PDF Word Dönüştürücü - PDF DOCX Çevirici | Kayıt Gerektirmez"
    },
    "footer_text": "© 2025 PDF to Word Converter. All rights reserved. | Powered by Dijita",
    "favicon_url": "",
    "og_image_url": "",
    "logo_url": "",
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

def validate_file_upload(file, max_size_mb=10):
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

    # Check file size FIRST before any other operations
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

        # Check for zero-size files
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

    if file_ext not in ALLOWED_EXTENSIONS_PDF:
        result['error_type'] = 'invalid_extension'
        result['error_message'] = get_text('only_pdf_accepted')
        return result

    result['valid'] = True
    return result

def detect_language():
    """Detect user language from browser or session"""
    if 'language' in session:
        return session['language']

    # Get browser language
    accept_language = request.headers.get('Accept-Language', 'en')
    if 'tr' in accept_language.lower():
        return 'tr'
    return 'en'

def get_text(key, lang=None):
    """Get localized text"""
    if lang is None:
        lang = detect_language()
    return LANGUAGES.get(lang, LANGUAGES['en']).get(key, key)

def convert_pdf_to_word(pdf_path, output_path):
    """Convert PDF to Word document with improved formatting and structure preservation"""
    try:
        # Create a new Word document
        doc = Document()

        # Extract text from PDF using pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                # Add page break for pages after the first one
                if page_num > 0:
                    doc.add_page_break()

                # Extract text with layout information
                text = page.extract_text(layout=True, x_tolerance=3, y_tolerance=3)
                
                if text:
                    # Process text line by line to preserve structure
                    lines = text.split('\n')
                    current_paragraph = []
                    
                    for line in lines:
                        line = line.strip()
                        
                        # Skip empty lines but use them as paragraph breaks
                        if not line:
                            if current_paragraph:
                                # Join current paragraph and add to document
                                paragraph_text = ' '.join(current_paragraph).strip()
                                if paragraph_text:
                                    # Detect if this looks like a header/title
                                    if (len(paragraph_text) < 100 and 
                                        (paragraph_text.isupper() or 
                                         any(char.isdigit() and '.' in paragraph_text for char in paragraph_text[:10]))):
                                        # Add as heading
                                        doc.add_heading(paragraph_text, level=2)
                                    else:
                                        # Add as regular paragraph
                                        para = doc.add_paragraph(paragraph_text)
                                        # Preserve some basic formatting
                                        if paragraph_text.startswith('• ') or paragraph_text.startswith('- '):
                                            para.style = 'List Bullet'
                                current_paragraph = []
                            continue
                        
                        # Detect potential list items
                        if (line.startswith('•') or line.startswith('-') or 
                            line.startswith('*') or 
                            (len(line) > 2 and line[0].isdigit() and line[1] in '.)')):
                            # If we have accumulated text, add it first
                            if current_paragraph:
                                paragraph_text = ' '.join(current_paragraph).strip()
                                if paragraph_text:
                                    doc.add_paragraph(paragraph_text)
                                current_paragraph = []
                            # Add list item
                            list_text = line.lstrip('•-*').lstrip('0123456789.)').strip()
                            if list_text:
                                para = doc.add_paragraph(list_text)
                                para.style = 'List Bullet'
                        else:
                            # Regular text line - accumulate for paragraph
                            current_paragraph.append(line)
                    
                    # Handle any remaining paragraph
                    if current_paragraph:
                        paragraph_text = ' '.join(current_paragraph).strip()
                        if paragraph_text:
                            if (len(paragraph_text) < 100 and 
                                (paragraph_text.isupper() or 
                                 any(char.isdigit() and '.' in paragraph_text for char in paragraph_text[:10]))):
                                doc.add_heading(paragraph_text, level=2)
                            else:
                                doc.add_paragraph(paragraph_text)

                # Extract tables only if they are clearly structured
                try:
                    tables = page.extract_tables(table_settings={
                        "vertical_strategy": "lines_strict",
                        "horizontal_strategy": "lines_strict",
                        "min_words_vertical": 3,
                        "min_words_horizontal": 3
                    })
                    
                    for table in tables:
                        if table and len(table) > 1 and len(table[0]) > 1:
                            # Only create table if it has meaningful structure
                            non_empty_cells = sum(1 for row in table for cell in row if cell and str(cell).strip())
                            total_cells = len(table) * len(table[0])
                            
                            # Only create table if more than 30% of cells have content
                            if non_empty_cells / total_cells > 0.3:
                                doc.add_paragraph()  # Add space before table
                                word_table = doc.add_table(rows=len(table), cols=len(table[0]))
                                word_table.style = 'Light List Accent 1'
                                
                                for i, row in enumerate(table):
                                    for j, cell in enumerate(row):
                                        if cell and str(cell).strip():
                                            cell_text = str(cell).strip()
                                            word_table.cell(i, j).text = cell_text
                                            # Make first row bold (header)
                                            if i == 0:
                                                word_table.cell(i, j).paragraphs[0].runs[0].bold = True
                                
                                doc.add_paragraph()  # Add space after table
                            else:
                                # If not a good table, treat as regular text
                                for row in table:
                                    row_text = ' '.join(str(cell).strip() for cell in row if cell and str(cell).strip())
                                    if row_text:
                                        doc.add_paragraph(row_text)
                                        
                except Exception:
                    pass  # Skip table extraction if it fails

        # Save the document
        doc.save(output_path)
        return True

    except Exception as e:
        raise Exception(f"PDF to Word conversion failed: {str(e)}")

@app.before_request
def before_request():
    """Clean up old files before each request"""
    cleanup_old_files()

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
    meta_desc = settings.get('language_meta_descriptions', {}).get(lang) or get_text('description', lang)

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

        # Validate file
        validation_result = validate_file_upload(file, max_size_mb)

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
                                 meta_description=get_text('description', lang),
                                 upload_error=validation_result['error_message'],
                                 error_type=validation_result['error_type'],
                                 FAQ_DATA=FAQ_DATA)

        # Sanitize Turkish characters in filename after validation passes
        sanitized_filename = sanitize_turkish_filename(file.filename)

        # Save uploaded PDF temporarily
        original_name = secure_filename(sanitized_filename)
        temp_pdf_path = os.path.join(UPLOAD_FOLDER, original_name)

        # Reset file stream position before saving
        file.stream.seek(0)
        file.save(temp_pdf_path)

        # Generate SEO-friendly output filename
        conversion_number = get_next_conversion_number()
        output_filename = f"converted-{conversion_number}.docx"
        output_path = os.path.join(CONVERTED_FOLDER, output_filename)

        # Convert PDF to Word
        convert_pdf_to_word(temp_pdf_path, output_path)

        # Calculate input file size in MB
        input_file_size_mb = validation_result['file_size'] / (1024 * 1024)

        # Update statistics with input file size
        update_stats(original_name, output_filename, input_file_size_mb)

        # Clean up temporary PDF
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)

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
            validation_result = validate_file_upload(file, max_size_mb)

            if not validation_result['valid']:
                # Log detailed error information
                error_details = f"{validation_result['error_message']} (Size: {validation_result.get('file_size', 0) / (1024*1024):.1f} MB, Limit: {max_size_mb} MB)"
                log_error('batch_upload_validation_failed', error_details, file.filename, ip_address)

                # Show user-friendly error message
                flash(f'{file.filename}: {validation_result["error_message"]}', 'error')
                continue

            # Sanitize Turkish characters in filename after validation passes
            sanitized_filename = sanitize_turkish_filename(file.filename)

            try:
                # Save uploaded PDF temporarily
                original_name = secure_filename(sanitized_filename)
                temp_pdf_path = os.path.join(UPLOAD_FOLDER, f'batch_{batch_id}_{original_name}')

                # Reset file stream position before saving
                file.stream.seek(0)
                file.save(temp_pdf_path)

                # Generate SEO-friendly output filename
                conversion_number = get_next_conversion_number()
                output_filename = f"converted-{conversion_number}.docx"
                output_path = os.path.join(batch_folder, output_filename)

                # Convert PDF to Word
                convert_pdf_to_word(temp_pdf_path, output_path)

                # Calculate input file size in MB
                input_file_size_mb = validation_result['file_size'] / (1024 * 1024)
                total_size_mb += input_file_size_mb

                # Update statistics with input file size
                update_stats(original_name, output_filename, input_file_size_mb)

                converted_files.append({
                    'original': original_name,
                    'converted': output_filename,
                    'size_mb': input_file_size_mb
                })

                # Clean up temporary PDF
                if os.path.exists(temp_pdf_path):
                    os.remove(temp_pdf_path)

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
        zip_filename = f'converted_pdfs_{batch_id}.zip'
        zip_path = os.path.join(CONVERTED_FOLDER, zip_filename)

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for converted_file in converted_files:
                file_path = os.path.join(batch_folder, converted_file['converted'])
                zipf.write(file_path, converted_file['converted'])

        # Clean up individual files
        shutil.rmtree(batch_folder)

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

# STATIC INFO PAGES
@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/cookies')
def cookies():
    return render_template('cookies.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    success = False
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()
        if name and email and message:
            contact_file = os.path.join('data', 'contact_messages.json')
            messages = []
            if os.path.exists(contact_file):
                try:
                    with open(contact_file, 'r', encoding='utf-8') as f:
                        messages = json.load(f)
                except Exception:
                    messages = []
            messages.append({
                'name': name,
                'email': email,
                'subject': subject,
                'message': message,
                'date': datetime.now().isoformat(),
                'ip': request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            })
            try:
                with open(contact_file, 'w', encoding='utf-8') as f:
                    json.dump(messages, f, ensure_ascii=False, indent=2)
            except Exception:
                pass
            success = True
    return render_template('contact.html', success=success)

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
        {'url': 'about', 'priority': '0.7', 'changefreq': 'monthly'},
        {'url': 'contact', 'priority': '0.7', 'changefreq': 'monthly'},
        {'url': 'privacy', 'priority': '0.5', 'changefreq': 'yearly'},
        {'url': 'cookies', 'priority': '0.5', 'changefreq': 'yearly'},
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

@app.route('/admin/save-branding', methods=['POST'])
@login_required
def save_branding():
    """Save site branding settings"""
    try:
        settings = load_settings()
        
        # Update branding settings
        settings['site_name'] = request.form.get('site_name', 'Dijita Panel')
        settings['site_subtitle'] = request.form.get('site_subtitle', 'Gelişmiş Kontrol Merkezi')
        
        # Handle admin logo upload
        if 'admin_logo' in request.files:
            admin_logo_file = request.files['admin_logo']
            if admin_logo_file.filename:
                try:
                    admin_logo_filename = f"admin_logo_{uuid.uuid4().hex[:8]}.{admin_logo_file.filename.rsplit('.', 1)[1].lower()}"
                    admin_logo_path = os.path.join(IMAGES_FOLDER, admin_logo_filename)
                    admin_logo_file.save(admin_logo_path)
                    settings['admin_logo_url'] = f"/static/images/{admin_logo_filename}"
                except Exception as e:
                    flash(f'Admin logo yükleme hatası: {str(e)}', 'error')
        
        save_settings(settings)
        flash('Branding ayarları başarıyla kaydedildi!', 'success')
        
    except Exception as e:
        flash(f'Branding ayarları kaydedilirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/upload-images', methods=['POST'])
@login_required
def upload_images():
    """Upload and save logo/image settings"""
    try:
        settings = load_settings()
        
        # Logo boyut ayarları
        settings['logo_desktop_width'] = request.form.get('logo_desktop_width', '400')
        settings['logo_desktop_height'] = request.form.get('logo_desktop_height', 'auto')
        settings['logo_mobile_width'] = request.form.get('logo_mobile_width', '280')
        settings['logo_mobile_height'] = request.form.get('logo_mobile_height', 'auto')
        
        # Ana logo yüklemesi
        if 'logo' in request.files:
            logo_file = request.files['logo']
            if logo_file.filename:
                try:
                    logo_filename = f"logo_{uuid.uuid4().hex[:8]}.{logo_file.filename.rsplit('.', 1)[1].lower()}"
                    logo_path = os.path.join(IMAGES_FOLDER, logo_filename)
                    logo_file.save(logo_path)
                    settings['logo_url'] = f"/static/images/{logo_filename}"
                except Exception as e:
                    flash(f'Logo yükleme hatası: {str(e)}', 'error')
        
        # Favicon yüklemesi
        if 'favicon' in request.files:
            favicon_file = request.files['favicon']
            if favicon_file.filename:
                try:
                    favicon_filename = f"favicon_{uuid.uuid4().hex[:8]}.{favicon_file.filename.rsplit('.', 1)[1].lower()}"
                    favicon_path = os.path.join(IMAGES_FOLDER, favicon_filename)
                    favicon_file.save(favicon_path)
                    settings['favicon_url'] = f"/static/images/{favicon_filename}"
                except Exception as e:
                    flash(f'Favicon yükleme hatası: {str(e)}', 'error')
        
        # OG Image yüklemesi
        if 'og_image' in request.files:
            og_file = request.files['og_image']
            if og_file.filename:
                try:
                    og_filename = f"og_image_{uuid.uuid4().hex[:8]}.{og_file.filename.rsplit('.', 1)[1].lower()}"
                    og_path = os.path.join(IMAGES_FOLDER, og_filename)
                    og_file.save(og_path)
                    settings['og_image_url'] = f"/static/images/{og_filename}"
                except Exception as e:
                    flash(f'OG Image yükleme hatası: {str(e)}', 'error')
        
        save_settings(settings)
        flash('Logo ve görsel ayarları başarıyla kaydedildi!', 'success')
        
    except Exception as e:
        flash(f'Logo ayarları kaydedilirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/save-settings', methods=['POST'])
@login_required
def save_admin_settings():
    """Save various admin settings based on settings_type"""
    try:
        settings = load_settings()
        config = load_config()
        settings_type = request.form.get('settings_type', 'general')
        
        if settings_type == 'seo':
            # SEO ayarları
            settings['seo_title'] = request.form.get('seo_title', '')
            settings['seo_description'] = request.form.get('seo_description', '')
            settings['seo_keywords'] = request.form.get('seo_keywords', '')
            settings['google_analytics_id'] = request.form.get('google_analytics_id', '')
            settings['google_search_console_id'] = request.form.get('google_search_console_id', '')
            settings['enable_hreflang'] = request.form.get('enable_hreflang') == 'on'
            
            # Robots ve Sitemap ayarları
            settings['auto_robots'] = request.form.get('auto_robots') == 'on'
            settings['robots_disallow'] = request.form.get('robots_disallow', '')
            settings['robots_allow'] = request.form.get('robots_allow', '')
            settings['robots_extra'] = request.form.get('robots_extra', '')
            settings['auto_sitemap'] = request.form.get('auto_sitemap') == 'on'
            settings['homepage_priority'] = request.form.get('homepage_priority', '1.0')
            settings['sitemap_changefreq'] = request.form.get('sitemap_changefreq', 'daily')
            settings['sitemap_hreflang'] = request.form.get('sitemap_hreflang') == 'on'
            settings['sitemap_extra_pages'] = request.form.get('sitemap_extra_pages', '')
            
            # Open Graph ayarları
            settings['og_image_url'] = request.form.get('og_image_url', '')
            settings['og_image_width'] = request.form.get('og_image_width', '1200')
            settings['og_image_height'] = request.form.get('og_image_height', '630')
            settings['structured_data_software'] = request.form.get('structured_data_software', '')
            settings['structured_data_faq'] = request.form.get('structured_data_faq', '')
            settings['preload_fonts'] = request.form.get('preload_fonts', '')
            settings['preload_css'] = request.form.get('preload_css', '')
            
            # Çok dilli SEO ayarları
            for lang in LANGUAGES.keys():
                title_key = f'seo_title_{lang}'
                desc_key = f'seo_description_{lang}'
                keywords_key = f'seo_keywords_{lang}'
                
                if title_key in request.form:
                    if 'language_titles' not in settings:
                        settings['language_titles'] = {}
                    settings['language_titles'][lang] = request.form.get(title_key, '')
                
                if desc_key in request.form:
                    if 'language_meta_descriptions' not in settings:
                        settings['language_meta_descriptions'] = {}
                    settings['language_meta_descriptions'][lang] = request.form.get(desc_key, '')
                
                if keywords_key in request.form:
                    if 'language_keywords' not in settings:
                        settings['language_keywords'] = {}
                    settings['language_keywords'][lang] = request.form.get(keywords_key, '')
            
            save_settings(settings)
            flash('SEO ayarları başarıyla kaydedildi!', 'success')
            
        elif settings_type == 'general':
            # Genel site ayarları
            config['max_upload_size_mb'] = float(request.form.get('max_upload_size', 10))
            settings['max_batch_files'] = int(request.form.get('max_batch_files', 20))
            settings['footer_text'] = request.form.get('footer_text', '')
            settings['custom_css'] = request.form.get('custom_css', '')
            
            save_config(config)
            save_settings(settings)
            flash('Genel ayarlar başarıyla kaydedildi!', 'success')
            
        elif settings_type == 'system':
            # Sistem ayarları
            config['delete_after_minutes'] = int(request.form.get('auto_cleanup_minutes', 60))
            
            save_config(config)
            flash('Sistem ayarları başarıyla kaydedildi!', 'success')
        
    except Exception as e:
        flash(f'Ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/save-multilingual-seo', methods=['POST'])
@login_required
def save_multilingual_seo():
    """Save multilingual SEO settings"""
    try:
        settings = load_settings()
        
        # Open Graph ayarları
        settings['og_image_url'] = request.form.get('og_image_url', '')
        settings['og_image_width'] = request.form.get('og_image_width', '1200')
        settings['og_image_height'] = request.form.get('og_image_height', '630')
        
        # Structured Data
        settings['structured_data_software'] = request.form.get('structured_data_software', '')
        settings['structured_data_faq'] = request.form.get('structured_data_faq', '')
        
        # Preload Resources
        settings['preload_fonts'] = request.form.get('preload_fonts', '')
        settings['preload_css'] = request.form.get('preload_css', '')
        
        save_settings(settings)
        flash('Çok dilli içerik başarıyla kaydedildi!', 'success')
        
    except Exception as e:
        flash(f'Çok dilli içerik kaydedilirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/save-config', methods=['POST'])
@login_required
def save_config_route():
    """Save general configuration"""
    try:
        config = load_config()
        
        config['max_upload_size_mb'] = float(request.form.get('max_upload_size_mb', 10))
        config['delete_after_minutes'] = int(request.form.get('delete_after_minutes', 60))
        config['ads_code'] = request.form.get('ads_code', '')
        config['success_message'] = request.form.get('success_message', '')
        
        save_config(config)
        flash('Genel ayarlar başarıyla kaydedildi!', 'success')
        
    except Exception as e:
        flash(f'Genel ayarlar kaydedilirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/kullanici-ekle', methods=['POST'])
@login_required
def add_user():
    """Add new user"""
    try:
        users_data = load_users()
        
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', 'user')
        
        if not username or not password:
            flash('Kullanıcı adı ve şifre boş olamaz!', 'error')
            return redirect(url_for('admin_panel'))
        
        # Check if username already exists
        for user in users_data['users']:
            if user['username'] == username:
                flash('Bu kullanıcı adı zaten mevcut!', 'error')
                return redirect(url_for('admin_panel'))
        
        # Add new user
        new_id = max([u['id'] for u in users_data['users']], default=0) + 1
        new_user = {
            'id': new_id,
            'username': username,
            'password': password,
            'role': role,
            'created_at': datetime.now().isoformat(),
            'last_login': None
        }
        users_data['users'].append(new_user)
        
        save_users(users_data)
        flash('Kullanıcı başarıyla eklendi!', 'success')
        
    except Exception as e:
        flash(f'Kullanıcı eklenirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/kullanici-duzenle/<int:user_id>', methods=['POST'])
@login_required
def edit_user(user_id):
    """Edit existing user"""
    try:
        users_data = load_users()
        
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', 'user')
        
        if not username:
            flash('Kullanıcı adı boş olamaz!', 'error')
            return redirect(url_for('admin_panel'))
        
        # Find and update user
        for user in users_data['users']:
            if user['id'] == user_id:
                user['username'] = username
                if password:  # Only update password if provided
                    user['password'] = password
                user['role'] = role
                break
        
        save_users(users_data)
        flash('Kullanıcı başarıyla güncellendi!', 'success')
        
    except Exception as e:
        flash(f'Kullanıcı güncellenirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/kullanici-sil/<int:user_id>', methods=['POST'])
@login_required
def delete_user_route(user_id):
    """Delete user"""
    try:
        # Prevent deleting yourself
        if session.get('user_id') == user_id:
            flash('Kendi hesabınızı silemezsiniz!', 'error')
            return redirect(url_for('admin_panel'))
        
        users_data = load_users()
        users_data['users'] = [u for u in users_data['users'] if u['id'] != user_id]
        save_users(users_data)
        
        flash('Kullanıcı başarıyla silindi!', 'success')
        
    except Exception as e:
        flash(f'Kullanıcı silinirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/clear-cache', methods=['POST'])
@login_required
def clear_cache():
    """Clear cache and temporary files"""
    try:
        # Clear upload folder
        for filename in os.listdir(UPLOAD_FOLDER):
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
        
        flash('Önbellek başarıyla temizlendi!', 'success')
        return jsonify({'status': 'success'})
        
    except Exception as e:
        flash(f'Önbellek temizlenirken hata oluştu: {str(e)}', 'error')
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/admin/optimize-db', methods=['POST'])
@login_required
def optimize_database():
    """Optimize database by cleaning old entries"""
    try:
        # Clean old stats entries
        stats = load_stats()
        if len(stats.get('conversions', [])) > 50:
            stats['conversions'] = stats['conversions'][-50:]
        save_stats(stats)
        
        # Clean old visitor logs
        if os.path.exists(VISITOR_LOG_FILE):
            with open(VISITOR_LOG_FILE, 'r', encoding='utf-8') as f:
                visitor_log = json.load(f)
            if len(visitor_log) > 500:
                visitor_log = visitor_log[-500:]
                with open(VISITOR_LOG_FILE, 'w', encoding='utf-8') as f:
                    json.dump(visitor_log, f, ensure_ascii=False, indent=2)
        
        flash('Veritabanı başarıyla optimize edildi!', 'success')
        return jsonify({'status': 'success'})
        
    except Exception as e:
        flash(f'Veritabanı optimize edilirken hata oluştu: {str(e)}', 'error')
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/admin/delete-user/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    """Delete user"""
    try:
        # Prevent deleting yourself
        if session.get('user_id') == user_id:
            flash('Kendi hesabınızı silemezsiniz!', 'error')
            return redirect(url_for('admin_panel'))
        
        users_data = load_users()
        users_data['users'] = [u for u in users_data['users'] if u['id'] != user_id]
        save_users(users_data)
        
        flash('Kullanıcı başarıyla silindi!', 'success')
        
    except Exception as e:
        flash(f'Kullanıcı silinirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/save-robots-sitemap', methods=['POST'])
@login_required
def save_robots_sitemap():
    """Save robots.txt and sitemap settings"""
    try:
        settings = load_settings()
        
        settings['auto_robots'] = request.form.get('auto_robots') == 'on'
        settings['robots_disallow'] = request.form.get('robots_disallow', '')
        settings['robots_allow'] = request.form.get('robots_allow', '')
        settings['robots_extra'] = request.form.get('robots_extra', '')
        
        settings['auto_sitemap'] = request.form.get('auto_sitemap') == 'on'
        settings['homepage_priority'] = request.form.get('homepage_priority', '1.0')
        settings['sitemap_changefreq'] = request.form.get('sitemap_changefreq', 'daily')
        settings['sitemap_hreflang'] = request.form.get('sitemap_hreflang') == 'on'
        settings['sitemap_extra_pages'] = request.form.get('sitemap_extra_pages', '')
        
        save_settings(settings)
        flash('Robots.txt ve Sitemap ayarları başarıyla kaydedildi!', 'success')
        
    except Exception as e:
        flash(f'Robots.txt ve Sitemap ayarları kaydedilirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/clear-stats', methods=['POST'])
@login_required
def clear_stats():
    """Clear all statistics"""
    try:
        save_stats(DEFAULT_STATS.copy())
        flash('İstatistikler başarıyla temizlendi!', 'success')
        
    except Exception as e:
        flash(f'İstatistikler temizlenirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))

@app.route('/admin/clear-files', methods=['POST'])
@login_required
def clear_files():
    """Clear all uploaded and converted files"""
    try:
        # Clear upload folder
        for filename in os.listdir(UPLOAD_FOLDER):
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
        
        # Clear converted folder
        for filename in os.listdir(CONVERTED_FOLDER):
            file_path = os.path.join(CONVERTED_FOLDER, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        
        flash('Tüm dosyalar başarıyla temizlendi!', 'success')
        
    except Exception as e:
        flash(f'Dosyalar temizlenirken hata oluştu: {str(e)}', 'error')
    
    return redirect(url_for('admin_panel'))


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

        # Prepare stats with additional info
        enhanced_stats = {
            'total_conversions': stats.get('total_conversions', 0),
            'total_data_mb': round(stats.get('total_data_mb', 0), 2),
            'average_size_mb': round(stats.get('total_data_mb', 0) / max(stats.get('total_conversions', 1), 1), 2),
            'last_5_conversions': recent_conversions,
            'last_updated': stats.get('last_updated', datetime.now().isoformat())
        }

        all_users = users_data.get('users', [])

        # Get daily stats for the last 7 days
        daily_stats = get_daily_stats_for_chart()

        # Get IP logs for admin view
        ip_logs = get_recent_ip_logs()

        return render_template('admin.html',
                             current_user=session.get('username'),
                             stats=enhanced_stats,
                             total_disk_usage=round(total_disk_usage, 2),
                             settings=settings,
                             config=config,
                             all_users=all_users,
                             languages=LANGUAGES,
                             language_names=LANGUAGE_NAMES,
                             daily_stats=daily_stats,
                             ip_logs=ip_logs,
                             get_text=get_text)

    except Exception as e:
        flash(f'Admin panel yüklenirken hata oluştu: {str(e)}', 'error')
        return redirect(url_for('login'))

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

def get_daily_stats_for_chart():
    """Get daily statistics for the last 7 days"""
    try:
        stats = load_stats()
        conversions = stats.get('conversions', [])
        
        # Get last 7 days
        today = datetime.now().date()
        daily_data = []
        
        for i in range(6, -1, -1):  # Last 7 days (6 days ago to today)
            target_date = today - timedelta(days=i)
            daily_count = 0
            
            for conversion in conversions:
                try:
                    conversion_date = datetime.fromisoformat(conversion['timestamp']).date()
                    if conversion_date == target_date:
                        daily_count += 1
                except (ValueError, KeyError):
                    continue
            
            daily_data.append({
                'date': target_date.isoformat(),
                'count': daily_count
            })
        
        return daily_data
    except Exception:
        # Return empty data if there's an error
        today = datetime.now().date()
        return [{'date': (today - timedelta(days=i)).isoformat(), 'count': 0} for i in range(6, -1, -1)]

def get_recent_ip_logs(limit=50):
    """Get recent IP logs with formatted time"""
    try:
        if not os.path.exists(VISITOR_LOG_FILE):
            return []
        
        with open(VISITOR_LOG_FILE, 'r', encoding='utf-8') as f:
            visitor_log = json.load(f)
        
        # Get last N entries and format them
        recent_logs = visitor_log[-limit:] if len(visitor_log) > limit else visitor_log
        
        formatted_logs = []
        for log in reversed(recent_logs):  # Most recent first
            try:
                timestamp = datetime.fromisoformat(log['timestamp'])
                formatted_time = timestamp.strftime('%Y-%m-%d %H:%M:%S')
                
                formatted_logs.append({
                    'ip_address': log.get('ip_address', 'Unknown'),
                    'country': log.get('country', 'Unknown'),
                    'formatted_time': formatted_time
                })
            except (ValueError, KeyError):
                continue
        
        return formatted_logs
    except Exception:
        return []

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