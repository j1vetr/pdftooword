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
        'language_selector': 'Language',
        # Post-conversion messages
        'conversion_completed': 'Conversion Completed! 🎉',
        'file_converted_successfully': 'has been successfully converted to PNG format.',
        'batch_conversion_completed': 'Batch Conversion Completed! 🎉',
        'files_converted_successfully': 'files have been successfully converted to PNG format.',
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
        'only_jpg_jpeg_accepted': 'Only JPG and JPEG files are accepted',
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
        'other_tools_title': 'Other Tools',
        'other_tools_subtitle': 'More conversion tools for your needs',
        'pdf_tool_title': 'PDF to JPG / PNG',
        'pdf_tool_desc': 'Convert PDF files to images',
        'share_title': 'Share this converter',
        'try_now': 'Try it now'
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
        'feature1_desc': 'Dosylarınızı saniyeler içinde PNG formatına dönüştürün',
        'feature2_title': '🔒 Güvenli İşlem',
        'feature2_desc': 'Dosylarınız güvenli sunucularımızda işlenir ve otomatik silinir',
        'feature3_title': '💎 Kalite Korunur',
        'feature3_desc': 'Dönüştürme işlemi sırasında görüntü kalitesi korunur',
        'faq_title': 'Sıkça Sorulan Sorular',
        'download_button': 'PNG Dosyasını İndir',
        'language_selector': 'Dil',
        # Post-conversion messages
        'conversion_completed': 'Dönüştürme Tamamlandı! 🎉',
        'file_converted_successfully': 'dosyanız başarıyla PNG formatına dönüştürüldü.',
        'batch_conversion_completed': 'Toplu Dönüştürme Tamamlandı! 🎉',
        'files_converted_successfully': 'dosya başarıyla PNG formatına dönüştürüldü.',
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
        'only_jpg_jpeg_accepted': 'Sadece JPG ve JPEG dosyları kabul edilmektedir',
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
        'share_title': 'Bu dönüştürücüyü paylaş',
        'try_now': 'Şimdi deneyin'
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
        'language_selector': 'Idioma',
        # Post-conversion messages
        'conversion_completed': 'Conversión Completada! 🎉',
        'file_converted_successfully': 'ha sido convertido exitosamente a formato PNG.',
        'batch_conversion_completed': 'Conversión por Lotes Completada! 🎉',
        'files_converted_successfully': 'archivos han sido convertidos exitosamente a formato PNG.',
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
        'only_jpg_jpeg_accepted': 'Solo se aceptan archivos JPG y JPEG',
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
        'share_title': 'Compartir este convertidor',
        'try_now': 'Pruébalo ahora'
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
        'language_selector': 'Sprache',
        # Post-conversion messages
        'conversion_completed': 'Konvertierung Abgeschlossen! 🎉',
        'file_converted_successfully': 'wurde erfolgreich in PNG-Format konvertiert.',
        'batch_conversion_completed': 'Stapel-Konvertierung Abgeschlossen! 🎉',
        'files_converted_successfully': 'Dateien wurden erfolgreich in PNG-Format konvertiert.',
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
        'only_jpg_jpeg_accepted': 'Nur JPG und JPEG Dateien werden akzeptiert',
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
        'share_title': 'Diesen Konverter teilen',
        'try_now': 'Jetzt ausprobieren'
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
        'language_selector': 'Langue',
        # Post-conversion messages
        'conversion_completed': 'Conversion Terminée! 🎉',
        'file_converted_successfully': 'a été converti avec succès au format PNG.',
        'batch_conversion_completed': 'Conversion par Lots Terminée! 🎉',
        'files_converted_successfully': 'fichiers ont été convertis avec succès au format PNG.',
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
        'only_jpg_jpeg_accepted': 'Seuls les fichiers JPG et JPEG sont acceptés',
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
        'share_title': 'Partager ce convertisseur',
        'try_now': 'Essayez maintenant'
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
        'language_selector': 'اللغة',
        # Post-conversion messages
        'conversion_completed': 'تم التحويل بنجاح! 🎉',
        'file_converted_successfully': 'تم تحويله بنجاح إلى تنسيق PNG.',
        'batch_conversion_completed': 'تم التحويل المجموعي بنجاح! 🎉',
        'files_converted_successfully': 'ملفات تم تحويلها بنجاح إلى تنسيق PNG.',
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
        'only_jpg_jpeg_accepted': 'يتم قبول ملفات JPG و JPEG فقط',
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
        'share_title': 'شارك هذا المحول',
        'try_now': 'جربه الآن'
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
        'language_selector': 'Язык',
        # Post-conversion messages
        'conversion_completed': 'Конвертация Завершена! 🎉',
        'file_converted_successfully': 'был успешно конвертирован в формат PNG.',
        'batch_conversion_completed': 'Пакетная Конвертация Завершена! 🎉',
        'files_converted_successfully': 'файлов было успешно конвертировано в формат PNG.',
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
        'only_jpg_jpeg_accepted': 'Принимаются только файлы JPG и JPEG',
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
        'share_title': 'Поделиться этим конвертером',
        'try_now': 'Попробовать сейчас'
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
        'language_selector': '语言',
        # Post-conversion messages
        'conversion_completed': '转换完成！ 🎉',
        'file_converted_successfully': '已成功转换为PNG格式。',
        'batch_conversion_completed': '批量转换完成！ 🎉',
        'files_converted_successfully': '个文件已成功转换为PNG格式。',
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
        'only_jpg_jpeg_accepted': '只接受JPG和JPEG文件',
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
        'share_title': '分享此转换器',
        'try_now': '立即尝试'
    },
    'hi': {
        'title': 'JPG से PNG कन्वर्टर - मुफ्त ऑनलाइन टूल',
        'description': ' अपनी JPG और JPEG फाइलों को PNG फॉर्मेट में तेज़ी से और सुरक्षित रूप से कन्वर्ट करें। बिल्कुल मुफ्त, गुणवत्ता की हानि के बिना।',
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
        'language_selector': 'भाषा',
        # Post-conversion messages
        'conversion_completed': 'रूपांतरण पूरा हुआ! 🎉',
        'file_converted_successfully': 'सफलतापूर्वक PNG प्रारूप में परिवर्तित हो गई है।',
        'batch_conversion_completed': 'बैच रूपांतरण पूरा हुआ! 🎉',
        'files_converted_successfully': 'फाइलें सफलतापूर्वक PNG प्रारूप में परिवर्तित हो गई हैं।',
        'total_size': 'कुल आकार:',
        'new_conversion': 'नया रूपांतरण',
        'download_zip': 'ZIP फाइल डाउनलोड करें',
        'converted_files': 'परिवर्तित फाइलें:',
        'selected_file': 'चयनित फाइल:',
        'selected_files': 'चयनित फाइलें:',
        'files': 'फाइलें',
        # Error messages
        'please_select_file': 'कृपया एक फाइल चुनें',
        'no_file_selected': 'कोई फाइल चयनित नहीं',
        'only_jpg_jpeg_accepted': ' केवल JPG और JPEG फाइलें स्वीकार की जाती हैं',
        'file_too_large': 'फाइल बहुत बड़ी है। अधिकतम',
        'can_upload': 'MB अपलोड किया जा सकता है।',
        'conversion_error': 'रूपांतरण के दौरान त्रुटि हुई:',
        'batch_conversion_error': 'बैच रूपांतरण के दौरान त्रुटि हुई:',
        'no_files_converted': 'कोई फाइल परिवर्तित नहीं हो सकी',
        'max_files_exceeded': 'अधिकतम',
        'files_can_be_selected': 'फाइलें चुनी जा सकती हैं',
        'file_too_large_max': 'फाइल बहुत बड़ी (अधिकतम:',
        'mb_per_file': 'MB प्रति फाइल)',
        'conversion_error_for_file': 'रूपांतरण त्रुटि',
        # Dynamic content
        'converting': 'रूपांतरित हो रहा है...',
        'converting_files': 'फाइलें रूपांतरित हो रही हैं...',
        'per_file': 'प्रति फाइल',
        # PNG to JPG specific texts
        'png_to_jpg_title': 'PNG से JPG कन्वर्टर - मुफ्त ऑनलाइन टूल',
        'png_to_jpg_main_heading': 'PNG से JPG कन्वर्टर',
        'png_to_jpg_subtitle': 'अपनी PNG फाइलों को JPG प्रारूप में कन्वर्ट करें',
        'png_to_jpg_supported_formats': 'समर्थित प्रारूप: PNG',
        'png_to_jpg_download_button': 'JPG फाइल डाउनलोड करें',
        'total_converted_data': 'कुल रूपांतरित डेटा',
        # Other Tools section
        'other_tools_title': 'अन्य उपकरण',
        'other_tools_subtitle': 'आपकी आवश्यकताओं के लिए अधिक रूपांतरण उपकरण',
        'pdf_tool_title': 'PDF से JPG / PNG',
        'pdf_tool_desc': 'PDF फाइलों को छवियों में बदलें',
        'share_title': 'इस कन्वर्टर को साझा करें',
        'try_now': 'अभी कोशिश करें'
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
            'answer': 'La conversión de JPG a PNG es el proceso de convertir archivos de imagen en formato JPEG a formato PNG. El formato PNG utiliza compresión sin pérdidas y admite transparencia, por lo que es preferido para el diseño de logotipos, gráficos web e impresión de alta calidad. Los archivos PNG pueden ser más grandes que JPEG pero la calidad de imagen se conserva perfectamente.'
        },
        {
            'question': '¿Es seguro el convertidor en línea de JPG a PNG?',
            'answer': 'Sí, nuestro convertidor de JPG a PNG es completamente seguro. Sus archivos cargados están protegidos con cifrado SSL y se eliminan automáticamente de nuestros servidores después del procesamiento. No se almacenan archivos ni se comparten con terceros. Su privacidad es nuestra prioridad.'
        },
        {
            'question': '¿Cuánto tiempo tarda la conversión de JPG a PNG?',
            'answer': 'La conversión de JPG a PNG generalmente toma entre 1-5 segundos. El tiempo de procesamiento puede variar según el tamaño del archivo y la velocidad de su internet. Gracias a nuestros servidores rápidos, even los archivos grandes se procesan rápidamente.'
        },
        {
            'question': '¿Cuáles son las ventajas del formato PNG sobre el formato JPG?',
            'answer': 'Las principales ventajas del formato PNG son: Calidad de imagen perfecta con compresión sin pérdidas, soporte de transparencia, mejor profundidad de color, compatibilidad perfecta en navegadores web. PNG es ideal especialmente para logotipos, diseño gráfico, capturas de pantalla e impresión de alta calidad.'
        },
        {
            'question': '¿Cuál es el tamaño máximo de archivo que puedo cargar?',
            'answer': 'Con nuestro convertidor de JPG a PNG, puede cargar archivos de hasta 10 MB de una vez. Este tamaño es suficiente para la mayoría de archivos de fotos e imágenes. Para archivos más grandes, puede comprimir su archivo primero o reducir su tamaño.'
        }
    ],
    'de': [
        {
            'question': 'Was ist JPG zu PNG Konvertierung und warum wird sie benötigt?',
            'answer': 'JPG zu PNG Konvertierung ist der Prozess der Umwandlung von JPEG-Format Bilddateien in PNG-Format. PNG-Format verwendet verlustfreie Komprimierung und unterstützt Transparenz, wodurch es für Logo-Design, Web-Grafiken und hochwertigen Druck bevorzugt wird. PNG-Dateien können größer als JPEG sein, aber die Bildqualität bleibt perfekt erhalten.'
        },
        {
            'question': 'Ist der Online JPG PNG Konverter sicher?',
            'answer': 'Ja, unser JPG PNG Konverter ist völlig sicher. Ihre hochgeladenen Dateien sind mit SSL-Verschlüsselung geschützt und werden nach der Verarbeitung automatisch von unseren Servern gelöscht. Keine Dateien werden gespeichert oder mit Dritten geteilt. Ihr Datenschutz ist unsere Priorität.'
        },
        {
            'question': 'Wie lange dauert die JPG PNG Konvertierung?',
            'answer': 'Die JPG zu PNG Konvertierung dauert normalerweise zwischen 1-5 Sekunden. Die Verarbeitungszeit kann je nach Dateigröße und Ihrer Internetgeschwindigkeit variieren. Dank unserer schnellen Server werden sogar große Dateien schnell verarbeitet.'
        },
        {
            'question': 'Was sind die Vorteile des PNG-Formats gegenüber dem JPG-Format?',
            'answer': 'Die Hauptvorteile des PNG-Formats sind: Perfekte Bildqualität mit verlustfreier Komprimierung, Transparenzunterstützung, bessere Farbtiefe, perfekte Kompatibilität in Webbrowsern. PNG ist ideal besonders für Logos, Grafikdesign, Screenshots und hochwertigen Druck.'
        },
        {
            'question': 'Wie groß darf die Datei sein, die ich hochladen kann?',
            'answer': 'Mit unserem JPG PNG Konverter können Sie Dateien bis zu 10 MB auf einmal hochladen. Diese Größe ist für die meisten Foto- und Bilddateien ausreichend. Für größere Dateien können Sie Ihre Datei zuerst komprimieren oder ihre Größe reduzieren.'
        }
    ],
    'fr': [
        {
            'question': 'Qu\'est-ce que la conversion JPG vers PNG et pourquoi est-elle nécessaire?',
            'answer': 'La conversion JPG vers PNG est le processus de conversion des fichiers d\'image au format JPEG vers le format PNG. Le format PNG utilise une compression sans perte et prend en charge la transparence, ce qui le rend préféré pour la conception de logos, les graphiques web et l\'impression de haute qualité. Les fichiers PNG peuvent être plus volumineux que JPEG mais la qualité d\'image est parfaitement préservée.'
        },
        {
            'question': 'Le convertisseur en ligne JPG PNG est-il sûr?',
            'answer': 'Oui, notre convertisseur JPG PNG est entièrement sûr. Vos fichiers téléchargés sont protégés par un cryptage SSL et supprimés automatiquement de nos serveurs après traitement. Aucun fichier n\'est stocké ou partagé avec des tiers. Votre confidentialité est notre priorité.'
        },
        {
            'question': 'Combien de temps prend la conversion JPG PNG?',
            'answer': 'La conversion JPG vers PNG prend généralement entre 1-5 secondes. Le temps de traitement peut varier en fonction de la taille du fichier et de votre vitesse Internet. Grâce à nos serveurs rapides, même les gros fichiers sont traités rapidement.'
        },
        {
            'question': 'Quels sont les avantages du format PNG par rapport au format JPG?',
            'answer': 'Les principaux avantages du format PNG sont: Qualité d\'image parfaite avec compression sans perte, support de transparence, meilleure profondeur de couleur, compatibilité parfaite dans les navigateurs web. PNG est idéal surtout pour les logos, la conception graphique, les captures d\'écran et l\'impression de haute qualité.'
        },
        {
            'question': 'Quelle est la taille maximale de fichier que je peux télécharger?',
            'answer': 'Avec notre convertisseur JPG PNG, vous pouvez télécharger des fichiers jusqu\'à 10 MB à la fois. Cette taille est suffisante pour la plupart des fichiers de photos et d\'images. Pour des fichiers plus volumineux, vous pouvez d\'abord comprimer votre fichier ou réduire sa taille.'
        }
    ],
    'ar': [
        {
            'question': 'ما هو تحويل JPG إلى PNG ولماذا هو مطلوب؟',
            'answer': 'تحويل JPG إلى PNG هو عملية تحويل ملفات الصور بتنسيق JPEG إلى تنسيق PNG. يستخدم تنسيق PNG ضغطًا بدون فقدان ويدعم الشفافية، مما يجعله مفضلاً لتصميم الشعارات والرسوم البيانية للويب والطباعة عالية الجودة. قد تكون ملفات PNG أكبر من JPEG ولكن جودة الصورة محفوظة بشكل مثالي.'
        },
        {
            'question': 'هل محول JPG PNG عبر الإنترنت آمن؟',
            'answer': 'نعم، محول JPG PNG الخاص بنا آمن تمامًا. ملفاتك المرفوعة محمية بتشفير SSL ويتم حذفها تلقائيًا من خوادمنا بعد المعالجة. لا يتم تخزين ملفات أو مشاركتها مع أطراف ثالثة. خصوصيتك هي أولويتنا.'
        },
        {
            'question': 'كم من الوقت يستغرق تحويل JPG PNG؟',
            'answer': 'يستغرق تحويل JPG إلى PNG عادة بين 1-5 ثواني. قد يختلف وقت المعالجة حسب حجم الملف وسرعة الإنترنت لديك. بفضل خوادمنا السريعة، حتى الملفات الكبيرة تتم معالجتها بسرعة.'
        },
        {
            'question': 'ما هي مزايا تنسيق PNG مقارنة بتنسيق JPG؟',
            'answer': 'المزايا الرئيسية لتنسيق PNG هي: جودة صورة مثالية مع ضغط بدون فقدان، دعم الشفافية، عمق لوني أفضل، توافق مثالي في متصفحات الويب. PNG مثالي خاصة للشعارات والتصميم الجرافيكي ولقطات الشاشة والطباعة عالية الجودة.'
        },
        {
            'question': 'ما هو الحد الأقصى لحجم الملف الذي يمكنني رفعه؟',
            'answer': 'مع محول JPG PNG الخاص بنا، يمكنك رفع ملفات تصل إلى 10 ميجابايت في المرة الواحدة. هذا الحجم كافٍ لمعظم ملفات الصور والرسوم. للملفات الأكبر، يمكنك ضغط ملفك أولاً أو تقليل حجمه.'
        }
    ],
    'ru': [
        {
            'question': 'Что такое конвертация JPG в PNG и зачем она нужна?',
            'answer': 'Конвертация JPG в PNG - это процесс преобразования файлов изображений формата JPEG в формат PNG. Формат PNG использует сжатие без потерь и поддерживает прозрачность, что делает его предпочтительным для дизайна логотипов, веб-графики и высококачественной печати. Файлы PNG могут быть больше чем JPEG, но качество изображения сохраняется идеально.'
        },
        {
            'question': 'Безопасен ли онлайн конвертер JPG PNG?',
            'answer': 'Да, наш конвертер JPG PNG полностью безопасен. Ваши загруженные файлы защищены SSL-шифрованием и автоматически удаляются с наших серверов после обработки. Никакие файлы не сохраняются и не передаются третьим лицам. Ваша конфиденциальность - наш приоритет.'
        },
        {
            'question': 'Сколько времени занимает конвертация JPG PNG?',
            'answer': 'Конвертация JPG в PNG обычно занимает от 1 до 5 секунд. Время обработки может варьироваться в зависимости от размера файла и скорости вашего интернета. Благодаря нашим быстрым серверам, даже большие файлы обрабатываются быстро.'
        },
        {
            'question': 'Каковы преимущества формата PNG перед форматом JPG?',
            'answer': 'Основные преимущества формата PNG: Идеальное качество изображения со сжатием без потерь, поддержка прозрачности, лучшая глубина цвета, идеальная совместимость в веб-браузерах. PNG идеален особенно для логотипов, графического дизайна, скриншотов и высококачественной печати.'
        },
        {
            'question': 'Какой максимальный размер файла я могу загрузить?',
            'answer': 'С нашим конвертером JPG PNG вы можете загружать файлы размером до 10 МБ за раз. Этого размера достаточно для большинства фото и изображений. Для более крупных файлов вы можете сначала сжать ваш файл или уменьшить его размер.'
        }
    ],
    'zh': [
        {
            'question': '什么是JPG转PNG转换，为什么需要它？',
            'answer': 'JPG转PNG转换是将JPEG格式图像文件转换为PNG格式的过程。PNG格式使用无损压缩并支持透明度，使其成为徽标设计、网络图形和高质量打印的首选。PNG文件可能比JPEG更大，但图像质量完美保存。'
        },
        {
            'question': '在线JPG PNG转换器安全吗？',
            'answer': '是的，我们的JPG PNG转换器完全安全。您上传的文件受SSL加密保护，处理后会自动从我们的服务器中删除。不会存储文件或与第三方共享。您的隐私是我们的优先考虑。'
        },
        {
            'question': 'JPG PNG转换需要多长时间？',
            'answer': 'JPG转PNG转换通常需要1-5秒。处理时间可能因文件大小和您的网络速度而有所不同。由于我们的快速服务器，即使是大文件也能快速处理。'
        },
        {
            'question': 'PNG格式相比JPG格式有什么优势？',
            'answer': 'PNG格式的主要优势是：无损压缩的完美图像质量，透明度支持，更好的色彩深度，在网络浏览器中的完美兼容性。PNG特别适合徽标、图形设计、屏幕截图和高质量打印。'
        },
        {
            'question': '我可以上传的最大文件大小是多少？',
            'answer': '使用我们的JPG PNG转换器，您可以一次上传最大10 MB的文件。这个大小对于大多数照片和图像文件来说是足够的。对于更大的文件，您可以先压缩文件或减小其大小。'
        }
    ],
    'hi': [
        {
            'question': 'JPG से PNG रूपांतरण क्या है और यह क्यों आवश्यक है?',
            'answer': 'JPG से PNG रूपांतरण JPEG प्रारूप की छवि फ़ाइलों को PNG प्रारूप में परिवर्तित करने की प्रक्रिया है। PNG प्रारूप हानिरहित संपीड़न का उपयोग करता है और पारदर्शिता का समर्थन करता है, जो इसे लोगो डिज़ाइन, वेब ग्राफिक्स और उच्च-गुणवत्ता मुद्रण के लिए पसंदीदा बनाता है। PNG फ़ाइलें JPEG से बड़ी हो सकती हैं लेकिन छवि गुणवत्ता पूर्ण रूप से संरक्षित रहती है।'
        },
        {
            'question': 'क्या ऑनलाइन JPG PNG कन्वर्टर सुरक्षित है?',
            'answer': 'हां, हमारा JPG PNG कन्वर्टर पूरी तरह से सुरक्षित है। आपकी अपलोड की गई फ़ाइलें SSL एन्क्रिप्शन से सुरक्षित हैं और प्रसंस्करण के बाद हमारे सर्वर से स्वचालित रूप से हटा दी जाती हैं। कोई फ़ाइलें संग्रहीत नहीं की जातीं या तीसरे पक्ष के साथ साझा नहीं की जातीं। आपकी गोपनीयता हमारी प्राथमिकता है।'
        },
        {
            'question': 'JPG PNG रूपांतरण में कितना समय लगता है?',
            'answer': 'JPG से PNG रूपांतरण आमतौर पर 1-5 सेकंड के बीच पूरा होता है। प्रसंस्करण का समय फ़ाइल के आकार और आपकी इंटरनेट की गति के आधार पर भिन्न हो सकता है। हमारे तेज़ सर्वर की बदौलत, बड़ी फ़ाइलें भी जल्दी प्रोसेस हो जाती हैं।'
        },
        {
            'question': 'JPG प्रारूप की तुलना में PNG प्रारूप के क्या फायदे हैं?',
            'answer': 'PNG प्रारूप के मुख्य फायदे हैं: हानिरहित संपीड़न के साथ पूर्ण छवि गुणवत्ता, पारदर्शिता समर्थन, बेहतर रंग गहराई, वेब ब्राउज़र में पूर्ण संगतता। PNG विशेष रूप से लोगो, ग्राफिक डिज़ाइन, स्क्रीनशॉट और उच्च-गुणवत्ता मुद्रण के लिए आदर्श है।'
        },
        {
            'question': 'मैं कितने MB तक की फ़ाइल अपलोड कर सकता हूं?',
            'answer': 'हमारे JPG PNG कन्वर्टर के साथ, आप एक बार में 10 MB तक की फ़ाइलें अपलोड कर सकते हैं। यह आकार अधिकांश फोटो और छवि फ़ाइलों के लिए पर्याप्त है। बड़ी फ़ाइलों के लिए, आप पहले अपनी फ़ाइल को संपीड़ित कर सकते हैं या इसका आकार कम कर सकते हैं।'
        }
    ]
}

# PNG to JPG specific FAQ data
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
            'question': 'PNG से JPG रूपांतरण क्या है और मुझे इसका उपयोग कब करना चाहिए?',
            'answer': 'PNG से JPG रूपांतरण PNG प्रारूप की छवियों को JPEG प्रारूप में बदलता है। यह तब उपयोगी है जब आपको वेब अपलोड, ईमेल अटैचमेंट या स्टोरेज ऑप्टिमाइज़ेशन के लिए छोटे फ़ाइल आकार की आवश्यकता होती है। JPG फ़ाइलें PNG से काफी छोटी होती हैं लेकिन लॉसी कम्प्रेशन का उपयोग करती हैं।'
        },
        {
            'question': 'क्या PNG को JPG में कनवर्ट करते समय मैं इमेज क्वालिटी खो दूंगा?',
            'answer': 'JPG लॉसी कम्प्रेशन का उपयोग करता है, इसलिए कुछ गुणवत्ता में कमी होगी। हालांकि, हमारा कन्वर्टर 85% गुणवत्ता को अनुकूलित करता है जो फ़ाइल साइज़ और विज़ुअल गुणवत्ता के बीच एक उत्कृष्ट संतुलन प्रदान करता है। अधिकांश उपयोगों के लिए, अंतर मुश्किल से ध्यान देने योग्य है।'
        },
        {
            'question': 'PNG को JPG में कनवर्ट करते समय पारदर्शिता का क्या होता है?',
            'answer': 'JPG प्रारूप पारदर्शिता का समर्थन नहीं करता है। पारदर्शी पृष्ठभूमि वाली PNG फ़ाइलों को कनवर्ट करते समय, हमारा कन्वर्टर स्वचालित रूप से पारदर्शी क्षेत्रों को सफ़ेद पृष्ठभूमि से बदल देता है ताकि छवि सही तरीके से प्रदर्शित हो।'
        },
        {
            'question': 'PNG से JPG रूपांतरण के बाद मेरी फ़ाइल कितनी छोटी होगी?',
            'answer': 'आमतौर पर, JPG फ़ाइलें समकक्ष PNG फ़ाइलों से 50-80% छोटी होती हैं। सटीक कमी छवि सामग्री पर निर्भर करती है - कई रंगों वाली तस्वीरें कम रंगों वाले ग्राफिक्स से अधिक संपीड़ित होती हैं। यह JPG को तस्वीरों और वेब छवियों के लिए आदर्श बनाता है।'
        },
        {
            'question': 'क्या PNG से JPG रूपांतरण सभी प्रकार की छवियों के लिए उपयुक्त है?',
            'answer': 'PNG से JPG तस्वीरों और कई रंगों वाली छवियों के लिए सबसे अच्छा काम करता है। लोगो, टेक्स्ट वाले ग्राफिक्स, या पारदर्शिता की आवश्यकता वाली छवियों के लिए, PNG प्रारूप को बनाए रखने की सिफारिश की जाती है। JPG तस्वीरों और जटिल छवियों के फ़ाइल आकार को कम करने के लिए बिल्कुल सही है.'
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

# Default configuration
DEFAULT_CONFIG = {
    "max_upload_size_mb": 10,
    "delete_after_minutes": 60,  # Changed from hours to minutes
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
    "language_titles": {
        "en": "JPG to PNG Converter - Free Online Tool",
        "tr": "JPG'den PNG'ye Dönüştürücü - Ücretsiz Online Araç",
        "es": "Conversor JPG a PNG - Herramienta Online Gratuita",
        "de": "JPG zu PNG Konverter - Kostenloses Online-Tool",
        "fr": "Convertisseur JPG vers PNG - Outil en Ligne Gratuit",
        "ar": "محول JPG إلى PNG - أداة مجانية عبر الإنترنت",
        "ru": "Конвертер JPG в PNG - Бесплатный Онлайн Инструмент",
        "zh": "JPG转PNG转换器 - 免费在线工具",
        "hi": "JPG से PNG कन्वर्टर - मुफ्त ऑनलाइन टूल"
    },
    "language_keywords": {
        "en": "jpg to png, jpeg to png, image converter, free online tool, photo conversion",
        "tr": "jpg png dönüştürücü, jpeg png çevirici, resim dönüştürücü, ücretsiz online araç",
        "es": "jpg a png, jpeg a png, convertidor de imágenes, herramienta gratuita en línea",
        "de": "jpg zu png, jpeg zu png, bildkonverter, kostenloses online-tool",
        "fr": "jpg vers png, jpeg vers png, convertisseur d'images, outil gratuit en ligne",
        "ar": "jpg إلى png, jpeg إلى png, محول الصور, أداة مجانية عبر الإنترنت",
        "ru": "jpg в png, jpeg в png, конвертер изображений, бесплатный онлайн инструмент",
        "zh": "jpg转png, jpeg转png, 图像转换器, 免费在线工具",
        "hi": "jpg से png, jpeg से png, इमेज कन्वर्टर, मुफ्त ऑनलाइन टूल"
    },
    "structured_data_software": "",
    "structured_data_faq": "",
    "preload_fonts": "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap",
    "preload_css": "",
    "footer_text": "© 2025 JPG to PNG Converter. All rights reserved. | Powered by Dijita",
    "favicon_url": "",
    "og_image_url": "",
    "og_image_width": "1200",
    "og_image_height": "630",
    "logo_url": "",
    # Added default values for logo dimensions
    "logo_desktop_width": "200",
    "logo_desktop_height": "50",
    "logo_mobile_width": "150",
    "logo_mobile_height": "40",
    "site_name": "Dijita Panel",
    "site_subtitle": "Gelişmiş Kontrol Merkezi",
    "admin_logo_url": ""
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
    else:  # jpg_to_png
        return LANGUAGES.get(lang, LANGUAGES['en']).get('description', 'JPG and JPEG files to PNG format.')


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
                    file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                    if file_time < cutoff_time:
                        try:
                            os.remove(file_path)
                        except OSError:
                            pass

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
    else:
        allowed_exts = ALLOWED_EXTENSIONS_PNG_TO_JPG
        allowed_ext_str = 'PNG'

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
        validation_result = validate_file_upload(file, 'jpg_to_png', max_size_mb)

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
                                 meta_description=get_meta_description(lang, 'jpg_to_png'),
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

            # STRICT VALIDATION: Check each file size before ANY processing
            validation_result = validate_file_upload(file, 'jpg_to_png', max_size_mb)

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

                # Calculate input file size in MB (from validation result)
                input_file_size_mb = validation_result['file_size'] / (1024 * 1024)
                total_size_mb += input_file_size_mb

                converted_files.append({
                    'original': original_name,
                    'converted': output_filename,
                    'size_mb': input_file_size_mb
                })

                # Update statistics for each file with input size
                update_stats(original_name, output_filename, input_file_size_mb)

            except Exception as e:
                flash(f'{sanitized_filename}: {texts["conversion_error_for_file"]} - {str(e)}', 'error')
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
    png_to_jpg_texts.update({
        'title': LANGUAGES[lang].get('png_to_jpg_title', LANGUAGES['en']['png_to_jpg_title']),
        'main_heading': LANGUAGES[lang].get('png_to_jpg_main_heading', LANGUAGES['en']['png_to_jpg_main_heading']),
        'subtitle': LANGUAGES[lang].get('png_to_jpg_subtitle', LANGUAGES['en']['png_to_jpg_subtitle']),
        'supported_formats': LANGUAGES[lang].get('png_to_jpg_supported_formats', LANGUAGES['en']['png_to_jpg_supported_formats']),
        'download_button': LANGUAGES[lang].get('png_to_jpg_download_button', LANGUAGES['en']['png_to_jpg_download_button']),
        'total_converted_data': LANGUAGES[lang].get('total_converted_data', LANGUAGES['en']['total_converted_data'])
    })

    # Generate hreflang tags
    hreflang_tags = []
    if settings.get('enable_hreflang', True):
        base_url = request.url_root.rstrip('/')
        for lang_code in LANGUAGES.keys():
            hreflang_tags.append({
                'lang': lang_code,
                'url': f"{base_url}/png-to-jpg?lang={lang_code}"
            })

    return render_template('png_to_jpg.html',
                         config=config,
                         settings=settings,
                         stats=get_stats_summary(),
                         lang=lang,
                         texts=png_to_jpg_texts,
                         faq_data=PNG_TO_JPG_FAQ_DATA.get(lang, PNG_TO_JPG_FAQ_DATA['en']),
                         language_names=LANGUAGE_NAMES,
                         all_languages=LANGUAGES,
                         meta_description=get_meta_description(lang, 'png_to_jpg'),
                         hreflang_tags=hreflang_tags,
                         FAQ_DATA=PNG_TO_JPG_FAQ_DATA)

@app.route('/upload-png-to-jpg', methods=['POST'])
def upload_png_to_jpg():
    config = load_config()
    settings = load_settings()
    ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()

    try:
        lang = session.get('language', 'en')
        batch_mode = request.form.get('batch_mode', 'false') == 'true'

        if batch_mode:
            # Handle batch upload
            if 'files' not in request.files:
                flash(LANGUAGES[lang]['no_file_selected'], 'error')
                return redirect(url_for('png_to_jpg_page', lang=lang))

            files = request.files.getlist('files')

            if not files or all(f.filename == '' for f in files):
                flash(LANGUAGES[lang]['no_file_selected'], 'error')
                return redirect(url_for('png_to_jpg_page', lang=lang))

            # Check file count limit
            max_files = settings.get('max_batch_files', 20)
            if len(files) > max_files:
                flash("Maximum {max_files} files are allowed for batch conversion.", 'error')
                return redirect(url_for('png_to_jpg_page', lang=lang))

            converted_files = []
            total_size_mb = 0

            # Create uploads and converted directories
            os.makedirs('uploads', exist_ok=True)
            os.makedirs('converted', exist_ok=True)

            try:
                for file in files:
                    if file.filename == '':
                        continue

                    original_name = file.filename
                    original_name_no_ext = os.path.splitext(original_name)[0]

                    # Check file extension
                    file_ext = original_name.split('.')[-1].lower()
                    if file_ext not in ['png']:
                        flash(f"File {original_name}: Only PNG files are allowed.", 'error')
                        return redirect(url_for('png_to_jpg_page', lang=lang))

                    # Read file content
                    file_content = file.read()
                    input_file_size_mb = len(file_content) / (1024 * 1024)

                    # Check file size
                    if input_file_size_mb > config['max_upload_size_mb']:
                        flash(f"File {original_name} ({input_file_size_mb:.1f} MB) exceeds the maximum limit of {config['max_upload_size_mb']} MB", 'error')
                        return redirect(url_for('png_to_jpg_page', lang=lang))

                    # Save uploaded file
                    unique_filename = f"{uuid.uuid4().hex}_{original_name}"
                    upload_path = os.path.join('uploads', unique_filename)

                    with open(upload_path, 'wb') as f:
                        f.write(file_content)

                    # Convert PNG to JPG
                    with Image.open(upload_path) as img:
                        # Convert RGBA to RGB (for transparency handling)
                        if img.mode in ('RGBA', 'LA'):
                            background = Image.new('RGB', img.size, (255, 255, 255))
                            if img.mode == 'RGBA':
                                background.paste(img, mask=img.split()[-1])
                            else:
                                background.paste(img)
                            img = background
                        elif img.mode != 'RGB':
                            img = img.convert('RGB')

                        # Generate output filename
                        output_filename = f"{uuid.uuid4().hex}_{original_name_no_ext}.jpg"
                        output_path = os.path.join('converted', output_filename)

                        # Save as JPG
                        img.save(output_path, 'JPEG', quality=95, optimize=True)

                        converted_files.append({
                            'original': original_name,
                            'converted': output_filename,
                            'size_mb': input_file_size_mb
                        })
                        total_size_mb += input_file_size_mb

                        # Update statistics with input file size
                        update_stats(original_name, output_filename, input_file_size_mb)

                    # Clean up uploaded file
                    os.remove(upload_path)

                # Create ZIP file
                zip_filename = f"converted_jpg_files_{uuid.uuid4().hex}.zip"
                zip_path = os.path.join('converted', zip_filename)

                with zipfile.ZipFile(zip_path, 'w') as zipf:
                    for converted_file in converted_files:
                        file_path = os.path.join('converted', converted_file['converted'])
                        zipf.write(file_path, converted_file['converted'])

                # Clean up individual converted files
                for converted_file in converted_files:
                    file_path = os.path.join('converted', converted_file['converted'])
                    if os.path.exists(file_path):
                        os.remove(file_path)

                batch_info = {
                    'file_count': len(converted_files),
                    'total_size_mb': round(total_size_mb, 2),
                    'files': converted_files
                }

                success_message = f"{len(converted_files)} {LANGUAGES[lang]['files_converted_successfully']}"
                flash(success_message, 'success')

                return render_template('png_to_jpg.html',
                                     converted_zip=zip_filename,
                                     batch_info=batch_info,
                                     config=config,
                                     settings=settings,
                                     stats=get_stats_summary(),
                                     lang=lang,
                                     texts=LANGUAGES[lang],
                                     all_languages=LANGUAGES,
                                     language_names=LANGUAGE_NAMES,
                                     faq_data=FAQ_DATA,
                                     meta_description=get_meta_description(lang, 'png_to_jpg'))

            except Exception as e:
                # Clean up any files that were created
                for converted_file in converted_files:
                    file_path = os.path.join('converted', converted_file['converted'])
                    if os.path.exists(file_path):
                        os.remove(file_path)
                flash(f"{LANGUAGES[lang]['conversion_error']}: {str(e)}", 'error')
                return redirect(url_for('png_to_jpg_page', lang=lang))

        else:
            # Handle single file upload (existing logic)
            if 'file' not in request.files:
                flash(LANGUAGES[lang]['no_file_selected'], 'error')
                return redirect(url_for('png_to_jpg_page', lang=lang))

            file = request.files['file']

            if file.filename == '':
                flash(LANGUAGES[lang]['no_file_selected'], 'error')
                return redirect(url_for('png_to_jpg_page', lang=lang))

            # Get original filename without extension
            original_name = file.filename
            original_name_no_ext = os.path.splitext(original_name)[0]

            # Check file extension
            file_ext = original_name.split('.')[-1].lower()
            if file_ext not in ['png']:
                error_message = f"Only PNG files are allowed. You uploaded a .{file_ext.upper()} file."
                return render_template('png_to_jpg.html',
                                     upload_error=error_message,
                                     error_type='invalid_extension',
                                     config=config,
                                     settings=settings,
                                     stats=get_stats_summary(),
                                     lang=lang,
                                     texts=LANGUAGES[lang],
                                     all_languages=LANGUAGES,
                                     language_names=LANGUAGE_NAMES,
                                     faq_data=FAQ_DATA,
                                     meta_description=get_meta_description(lang, 'png_to_jpg'))

            # Read file content to check actual size
            file_content = file.read()
            input_file_size_mb = len(file_content) / (1024 * 1024)

            # Check file size
            if input_file_size_mb > config['max_upload_size_mb']:
                error_message = f"File size ({input_file_size_mb:.1f} MB) exceeds the maximum limit of {config['max_upload_size_mb']} MB"
                return render_template('png_to_jpg.html',
                                     upload_error=error_message,
                                     error_type='file_too_large',
                                     config=config,
                                     settings=settings,
                                     stats=get_stats_summary(),
                                     lang=lang,
                                     texts=LANGUAGES[lang],
                                     all_languages=LANGUAGES,
                                     language_names=LANGUAGE_NAMES,
                                     faq_data=FAQ_DATA,
                                     meta_description=get_meta_description(lang, 'png_to_jpg'))

            # Create uploads directory if it doesn't exist
            os.makedirs('uploads', exist_ok=True)

            # Save uploaded file
            unique_filename = f"{uuid.uuid4().hex}_{original_name}"
            upload_path = os.path.join('uploads', unique_filename)

            # Write the file content we already read
            with open(upload_path, 'wb') as f:
                f.write(file_content)

            # Convert PNG to JPG using PIL
            try:
                with Image.open(upload_path) as img:
                    # Convert RGBA to RGB (for transparency handling)
                    if img.mode in ('RGBA', 'LA'):
                        # Create white background
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'RGBA':
                            background.paste(img, mask=img.split()[-1])  # Use alpha channel as mask
                        else:
                            background.paste(img)
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')

                    # Create converted directory if it doesn't exist
                    os.makedirs('converted', exist_ok=True)

                    # Generate output filename
                    output_filename = f"{uuid.uuid4().hex}_{original_name_no_ext}.jpg"
                    output_path = os.path.join('converted', output_filename)

                    # Save as JPG with high quality
                    img.save(output_path, 'JPEG', quality=95, optimize=True)

                    # Update statistics with input file size
                    update_stats(original_name, output_filename, input_file_size_mb)

                    # Clean up uploaded file
                    os.remove(upload_path)

                    success_message = f"{LANGUAGES[lang]['file_converted_successfully']}"
                    flash(success_message, 'success')

                    return render_template('png_to_jpg.html',
                                         converted_file=output_filename,
                                         original_filename=original_name,
                                         config=config,
                                         settings=settings,
                                         stats=get_stats_summary(),
                                         lang=lang,
                                         texts=LANGUAGES[lang],
                                         all_languages=LANGUAGES,
                                         language_names=LANGUAGE_NAMES,
                                         faq_data=FAQ_DATA,
                                         meta_description=get_meta_description(lang, 'png_to_jpg'))

            except Exception as e:
                # Clean up uploaded file
                if os.path.exists(upload_path):
                    os.remove(upload_path)
                flash(f"{LANGUAGES[lang]['conversion_error']}: {str(e)}", 'error')
                return redirect(url_for('png_to_jpg_page', lang=lang))

    except Exception as e:
        flash(f"{LANGUAGES[lang]['conversion_error']}: {str(e)}", 'error')
        return redirect(url_for('png_to_jpg_page', lang=lang))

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
        {'url': 'png-to-jpg', 'priority': '0.8', 'changefreq': 'weekly'},  # PNG to JPG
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
    allow_paths = settings.get('robots_allow', '/\n/png-to-jpg').strip().split('\n')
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
            'delete_after_hours': int(request.form.get('delete_after_hours', 48)),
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

        # Language-specific meta descriptions
        language_meta_descriptions = {}
        for lang in LANGUAGES.keys():
            desc_key = f'meta_description_{lang}'
            if request.form.get(desc_key):
                language_meta_descriptions[lang] = request.form.get(desc_key)

        if language_meta_descriptions:
            settings['language_meta_descriptions'] = language_meta_descriptions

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
                desc_key = f'seo_description_{lang}'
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