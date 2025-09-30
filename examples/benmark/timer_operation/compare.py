#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt
import glob
import os
import sys

def find_latest_results():
    """Tìm thư mục kết quả mới nhất"""
    sw_dirs = glob.glob('result_*')
    legacy_dirs = glob.glob('legacy_result_*')

    sw_dir = max(sw_dirs, key=os.path.getctime) if sw_dirs else None
    legacy_dir = max(legacy_dirs, key=os.path.getctime) if legacy_dirs else None

    return sw_dir, legacy_dir

def load_data_safely(file_path):
    """Load CSV data với error handling"""
    try:
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            # Convert to numeric, coerce errors to NaN
            for col in df.columns:
                if col != 'timestamp':
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            # Drop rows with NaN values
            df = df.dropna()
            return df if not df.empty else None
        else:
            print(f"⚠️  File not found: {file_path}")
            return None
    except Exception as e:
        print(f"❌ Error loading {file_path}: {e}")
        return None

def main():
    print("🔍 Framework Performance Comparison Tool")
    print("=" * 50)
    
    # Tìm thư mục kết quả mới nhất
    sw_dir, legacy_dir = find_latest_results()
    
    print(f"🔷 Executor: {sw_dir}")
    print(f"🔶 Legacy: {legacy_dir}")
    
    if not sw_dir and not legacy_dir:
        print("❌ Không tìm thấy dữ liệu nào!")
        print("Hãy chạy:")
        print("  ./monitor_test.sh program 1000 100 30")
        print("  ./legacy_monitor_test.sh program 1000 100 30")
        sys.exit(1)
    
    # Load dữ liệu
    sw_process = None
    sw_system = None
    legacy_process = None
    legacy_system = None
    
    if sw_dir:
        sw_process = load_data_safely(f'{sw_dir}/process_stats.csv')
        sw_system = load_data_safely(f'{sw_dir}/system_load.csv')
    
    if legacy_dir:
        legacy_process = load_data_safely(f'{legacy_dir}/process_stats.csv')
        legacy_system = load_data_safely(f'{legacy_dir}/system_load.csv')
    
    if sw_process is None and legacy_process is None:
        print("❌ Không có dữ liệu process hợp lệ!")
        sys.exit(1)
    
    # Tạo comparison chart
    print("\n📊 Creating comparison chart...")
    
    # Setup matplotlib
    plt.style.use('default')
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Executor vs Legacy Looper Performance Comparison', fontsize=16, fontweight='bold')
    
    # Colors
    sw_color = '#1f77b4'    # Blue
    legacy_color = '#ff7f0e' # Orange
    
    # Track if we have any data to plot
    has_data = False
    
    # Plot Executor data
    if sw_process is not None:
        print("📈 Plotting Executor data...")
        has_data = True
        ax1.plot(sw_process['timestamp'], sw_process['cpu_percent'], 
                color=sw_color, label='Executor', linewidth=2)
        ax2.plot(sw_process['timestamp'], sw_process['memory_mb'], 
                color=sw_color, label='Executor', linewidth=2)
        
        if 'threads' in sw_process.columns:
            ax3.plot(sw_process['timestamp'], sw_process['threads'], 
                    color=sw_color, label='Executor', linewidth=2)
        
        if sw_system is not None and 'load_1min' in sw_system.columns:
            ax4.plot(sw_system['timestamp'], sw_system['load_1min'], 
                    color=sw_color, label='Executor', linewidth=2)
    
    # Plot Legacy data
    if legacy_process is not None:
        print("📈 Plotting Legacy Looper data...")
        has_data = True
        ax1.plot(legacy_process['timestamp'], legacy_process['cpu_percent'], 
                color=legacy_color, label='Legacy Looper', linewidth=2, linestyle='--')
        ax2.plot(legacy_process['timestamp'], legacy_process['memory_mb'], 
                color=legacy_color, label='Legacy Looper', linewidth=2, linestyle='--')
        
        if 'threads' in legacy_process.columns:
            ax3.plot(legacy_process['timestamp'], legacy_process['threads'], 
                    color=legacy_color, label='Legacy Looper', linewidth=2, linestyle='--')
        
        if legacy_system is not None and 'load_1min' in legacy_system.columns:
            ax4.plot(legacy_system['timestamp'], legacy_system['load_1min'], 
                    color=legacy_color, label='Legacy Looper', linewidth=2, linestyle='--')
    
    if not has_data:
        print("❌ Không có dữ liệu để plot!")
        return
    
    # Formatting - chỉ thêm legend nếu có data
    ax1.set_title('CPU Usage (%)', fontweight='bold')
    ax1.set_xlabel('Time (seconds)')
    ax1.set_ylabel('CPU %')
    ax1.grid(True, alpha=0.3)
    # Chỉ thêm legend nếu có lines
    if ax1.get_lines():
        ax1.legend()
    
    ax2.set_title('Memory Usage (MB)', fontweight='bold')
    ax2.set_xlabel('Time (seconds)')
    ax2.set_ylabel('Memory (MB)')
    ax2.grid(True, alpha=0.3)
    if ax2.get_lines():
        ax2.legend()
    
    ax3.set_title('Thread Count', fontweight='bold')
    ax3.set_xlabel('Time (seconds)')
    ax3.set_ylabel('Threads')
    ax3.grid(True, alpha=0.3)
    if ax3.get_lines():
        ax3.legend()
    
    ax4.set_title('System Load (1min avg)', fontweight='bold')
    ax4.set_xlabel('Time (seconds)')
    ax4.set_ylabel('Load Average')
    ax4.grid(True, alpha=0.3)
    if ax4.get_lines():
        ax4.legend()
    
    # Save chart
    plt.tight_layout()
    plt.savefig('comparison.png', dpi=300, bbox_inches='tight')
    print("✅ Saved: comparison.png")
    
    # Print detailed statistics
    print("\n" + "=" * 60)
    print("📊 DETAILED COMPARISON STATISTICS")
    print("=" * 60)
    
    if sw_process is not None:
        print(f"\n🔷 SW TASK FRAMEWORK:")
        print(f"  CPU - Average: {sw_process['cpu_percent'].mean():.2f}%, Peak: {sw_process['cpu_percent'].max():.2f}%")
        print(f"  Memory - Average: {sw_process['memory_mb'].mean():.2f}MB, Peak: {sw_process['memory_mb'].max():.2f}MB")
        if 'threads' in sw_process.columns:
            print(f"  Threads - Max: {sw_process['threads'].max():.0f}")
        print(f"  Duration: {sw_process['timestamp'].max():.1f} seconds")
    
    if legacy_process is not None:
        print(f"\n🔶 LEGACY LOOPER FRAMEWORK:")
        print(f"  CPU - Average: {legacy_process['cpu_percent'].mean():.2f}%, Peak: {legacy_process['cpu_percent'].max():.2f}%")
        print(f"  Memory - Average: {legacy_process['memory_mb'].mean():.2f}MB, Peak: {legacy_process['memory_mb'].max():.2f}MB")
        if 'threads' in legacy_process.columns:
            print(f"  Threads - Max: {legacy_process['threads'].max():.0f}")
        print(f"  Duration: {legacy_process['timestamp'].max():.1f} seconds")
    
    # Direct comparison
    if sw_process is not None and legacy_process is not None:
        print(f"\n📈 DIRECT COMPARISON:")
        
        sw_avg_cpu = sw_process['cpu_percent'].mean()
        legacy_avg_cpu = legacy_process['cpu_percent'].mean()
        cpu_diff = ((legacy_avg_cpu - sw_avg_cpu) / sw_avg_cpu) * 100 if sw_avg_cpu > 0 else 0
        
        sw_avg_mem = sw_process['memory_mb'].mean()
        legacy_avg_mem = legacy_process['memory_mb'].mean()
        mem_diff = ((legacy_avg_mem - sw_avg_mem) / sw_avg_mem) * 100 if sw_avg_mem > 0 else 0
        
        print(f"  CPU Usage: Legacy Looper is {cpu_diff:+.1f}% vs Executor")
        print(f"  Memory Usage: Legacy Looper is {mem_diff:+.1f}% vs Executor")
        
        # Performance verdict
        if abs(cpu_diff) < 5:
            cpu_verdict = "✅ Similar CPU performance"
        elif cpu_diff < 0:
            cpu_verdict = f"✅ Legacy Looper is {abs(cpu_diff):.1f}% more CPU efficient"
        else:
            cpu_verdict = f"⚠️  Legacy Looper uses {cpu_diff:.1f}% more CPU"
        
        if abs(mem_diff) < 5:
            mem_verdict = "✅ Similar memory usage"
        elif mem_diff < 0:
            mem_verdict = f"✅ Legacy Looper uses {abs(mem_diff):.1f}% less memory"
        else:
            mem_verdict = f"⚠️  Legacy Looper uses {mem_diff:.1f}% more memory"
        
        print(f"\n🎯 VERDICT:")
        print(f"  {cpu_verdict}")
        print(f"  {mem_verdict}")
    
    print(f"\n🎉 Analysis completed!")
    print(f"📈 Check visualization: comparison.png")
    
    # Hiển thị chart nếu có thể
    try:
        plt.show()
    except:
        pass

if __name__ == "__main__":
    main()