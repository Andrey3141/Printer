#!/usr/bin/env python3
import subprocess
import os
import tempfile

def test_hpcups_directly():
    """
    Тестируем hpcups напрямую
    """
    print("🎯 ТЕСТИРУЕМ HPCUPS НАПРЯМУЮ")
    print("="*60)
    
    # Создаем простой текстовый файл
    test_content = "TEST HP DESKJET 1510\n\nDirect hpcups test\n\n"
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(test_content)
        txt_file = f.name
    
    print(f"📄 Создан файл: {txt_file}")
    
    # 1. Конвертируем текст в PDF
    print("\n🔧 texttopdf...")
    pdf_result = subprocess.run([
        '/usr/lib/cups/filter/texttopdf',
        '1', 'lenovo', 'Test', '1', '', txt_file
    ], capture_output=True)
    
    if pdf_result.returncode != 0:
        print(f"❌ texttopdf ошибка: {pdf_result.stderr[:100]}")
        return
    
    pdf_data = pdf_result.stdout
    print(f"✅ PDF: {len(pdf_data)} байт")
    
    # 2. Конвертируем PDF в raster
    print("\n🔧 pdftoraster...")
    
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.pdf', delete=False) as f:
        f.write(pdf_data)
        pdf_file = f.name
    
    raster_result = subprocess.run([
        '/usr/lib/cups/filter/pdftoraster',
        '1', 'lenovo', 'Test', '1', '', pdf_file
    ], capture_output=True)
    
    if raster_result.returncode != 0:
        print(f"❌ pdftoraster ошибка: {raster_result.stderr[:100]}")
        return
    
    raster_data = raster_result.stdout
    print(f"✅ Raster: {len(raster_data)} байт")
    
    # 3. Конвертируем raster в hpcups (PCL)
    print("\n🔧 rastertohpcups...")
    
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.ras', delete=False) as f:
        f.write(raster_data)
        ras_file = f.name
    
    hpcups_result = subprocess.run([
        '/usr/lib/cups/filter/rastertohpcups',
        '1', 'lenovo', 'Test', '1', '', ras_file
    ], capture_output=True)
    
    if hpcups_result.returncode != 0:
        print(f"❌ rastertohpcups ошибка: {hpcups_result.stderr[:100]}")
        return
    
    hpcups_data = hpcups_result.stdout
    print(f"✅ hpcups output: {len(hpcups_data)} байт")
    
    # Сохраняем результат
    with open('hpcups_direct_output.bin', 'wb') as f:
        f.write(hpcups_data)
    
    print(f"\n💾 Сохранено в hpcups_direct_output.bin")
    
    # Анализируем первые 200 байт
    print("\n🔍 АНАЛИЗ ПЕРВЫХ 200 БАЙТ:")
    
    data = hpcups_data[:200]
    for i in range(0, len(data), 16):
        chunk = data[i:i+16]
        hex_str = ' '.join(f'{b:02x}' for b in chunk)
        ascii_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
        print(f"{i:04x}: {hex_str:<48} {ascii_str}")
    
    # Ищем PCL команды
    print("\n🎯 ПОИСК PCL КОМАНД:")
    
    # Ищем ESC последовательности
    esc_positions = []
    for i in range(len(data)):
        if data[i] == 0x1B:  # ESC
            esc_positions.append(i)
    
    if esc_positions:
        print(f"✅ Найдено {len(esc_positions)} ESC последовательностей")
        for pos in esc_positions[:5]:
            if pos + 1 < len(data):
                cmd = data[pos+1]
                print(f"   Позиция {pos}: ESC 0x{cmd:02X} ({chr(cmd) if 32 <= cmd < 127 else '?'})")
    
    # Ищем PJL
    if b'@PJL' in data:
        print("✅ Найден PJL заголовок")
    
    # Ищем Form Feed
    if b'\x0C' in data:
        print("✅ Найден Form Feed (0x0C)")
    
    # Очистка
    os.unlink(txt_file)
    os.unlink(pdf_file)
    os.unlink(ras_file)
    
    print("\n" + "="*60)
    print("📱 ДЛЯ ANDROID:")
    print("="*60)
    print("1. Скопируй файл hpcups_direct_output.bin")
    print("2. Отправь эти байты через USB на принтер")
    print("3. Используй Interface 1, Endpoint 0x08 OUT")
    
    # Создаем hex строку для Kotlin
    if len(hpcups_data) > 0:
        first_100 = hpcups_data[:100]
        hex_bytes = ', '.join(f'0x{b:02x}' for b in first_100)
        print(f"\n📝 Kotlin код (первые 100 байт):")
        print(f"private val HP_COMMANDS = byteArrayOf({hex_bytes})")

def simple_pcl_test():
    """
    Создает простую PCL команду для теста
    """
    print("\n" + "="*60)
    print("🎯 ПРОСТАЯ PCL КОМАНДА ДЛЯ ТЕСТА")
    print("="*60)
    
    # Простейшая PCL команда
    pcl_data = bytearray()
    
    # PCL Reset
    pcl_data.append(0x1B)  # ESC
    pcl_data.append(0x45)  # E
    
    # Portrait orientation
    pcl_data.extend(b'\x1b&l0O')
    
    # 300 DPI
    pcl_data.extend(b'\x1b*t300R')
    
    # Начало страницы
    pcl_data.extend(b'\x1b&l0E')
    
    # Позиция
    pcl_data.extend(b'\x1b*p0x0Y')
    
    # Текст
    pcl_data.extend(b'\x1b(s0p10h0s0b3T')  # Шрифт
    pcl_data.extend(b'SIMPLE PCL TEST\n\n')
    pcl_data.extend(b'HP Deskjet 1510\n')
    pcl_data.extend(b'If this prints - use PCL!\n')
    pcl_data.extend(b'\n\n\n\n\n')
    
    # Form Feed
    pcl_data.append(0x0C)
    
    # PCL Reset
    pcl_data.append(0x1B)  # ESC
    pcl_data.append(0x45)  # E
    
    with open('simple_pcl_test.bin', 'wb') as f:
        f.write(pcl_data)
    
    print(f"✅ Создан файл simple_pcl_test.bin ({len(pcl_data)} байт)")
    
    # Hex для Kotlin
    hex_bytes = ', '.join(f'0x{b:02x}' for b in pcl_data[:50])
    print(f"\n📝 Kotlin код (первые 50 байт):")
    print(f"byteArrayOf({hex_bytes})")

if __name__ == "__main__":
    print("=" * 60)
    print("🎯 ГЕНЕРАЦИЯ КОМАНД HPCUPS ДЛЯ ANDROID")
    print("=" * 60)
    
    print("\nВыберите вариант:")
    print("1. Запустить hpcups цепочку фильтров")
    print("2. Создать простую PCL команду")
    print("3. Проанализировать существующий файл")
    
    choice = input("\nВаш выбор (1-3): ").strip()
    
    if choice == "1":
        test_hpcups_directly()
    elif choice == "2":
        simple_pcl_test()
    elif choice == "3":
        if os.path.exists('hpcups_direct_output.bin'):
            with open('hpcups_direct_output.bin', 'rb') as f:
                data = f.read()
            
            print(f"📊 Размер файла: {len(data)} байт")
            
            # Анализ
            print("\n🔍 АНАЛИЗ:")
            
            # Ищем ESC E (Reset)
            if b'\x1bE' in data:
                print("✅ Найден PCL Reset (ESC E)")
            
            # Ищем Form Feed
            ff_count = data.count(b'\x0C')
            print(f"✅ Form Feed: {ff_count} раз")
            
            # Первые 100 байт
            print("\n📈 ПЕРВЫЕ 100 БАЙТ:")
            first_100 = data[:100]
            for i in range(0, len(first_100), 16):
                chunk = first_100[i:i+16]
                hex_str = ' '.join(f'{b:02x}' for b in chunk)
                ascii_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
                print(f"{i:04x}: {hex_str:<48} {ascii_str}")
        else:
            print("❌ Файл hpcups_direct_output.bin не найден")
    else:
        print("❌ Неверный выбор")
