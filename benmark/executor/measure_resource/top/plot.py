#!/usr/bin/env python3
import json
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime

class TopComparisonVisualizer:  # ✅ Renamed class from HtopComparisonVisualizer
    def __init__(self):
        self.sw_data = None
        self.legacy_data = None

    def load_data(self, sw_file, legacy_file):
        """Load monitoring data from JSON files"""
        try:
            with open(sw_file, 'r') as f:
                self.sw_data = json.load(f)
            print(f"✅ Loaded Executor data: {len(self.sw_data.get('timestamps', []))} samples")
            
            with open(legacy_file, 'r') as f:
                self.legacy_data = json.load(f)
            print(f"✅ Loaded Legacy data: {len(self.legacy_data.get('timestamps', []))} samples")
            
            return True
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False

    def create_comparison_plots(self):  # ✅ Renamed method
        """Create top-style comparison plots"""
        if not self.sw_data or not self.legacy_data:
            print("❌ No data to plot")
            return False
        
        # Create 2x2 plot layout
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 10))
        
        # Plot 1: Memory Usage (RSS)
        self.plot_memory_comparison(ax1)
        
        # Plot 2: CPU Usage
        self.plot_cpu_comparison(ax2)
        
        # Plot 3: Thread Count
        self.plot_thread_comparison(ax3)
        
        # Plot 4: Virtual Memory
        self.plot_virtual_memory_comparison(ax4)
        
        plt.tight_layout()
        
        # Save plot
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"top_comparison_{timestamp}.png"  # ✅ Renamed file
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Top comparison plot saved: {filename}")
        
        # Print detailed comparison
        self.print_comparison()  # ✅ Renamed method
        
        return True

    def plot_memory_comparison(self, ax):
        """Plot memory usage comparison (top RSS style)"""
        sw_times = self.sw_data.get('timestamps', [])
        sw_memory = self.sw_data.get('memory_mb', [])
        legacy_times = self.legacy_data.get('timestamps', [])
        legacy_memory = self.legacy_data.get('memory_mb', [])
        
        ax.plot(sw_times, sw_memory, 'blue', linewidth=2, label='Executor Memory', marker='o', markersize=3)
        ax.plot(legacy_times, legacy_memory, 'red', linewidth=2, label='Legacy Memory', marker='s', markersize=3)
        
        ax.set_title('Memory Usage Comparison (RSS - top style)', fontweight='bold', fontsize=12)  # ✅ Fixed title
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Memory Usage (MB)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Add statistics
        sw_max = max(sw_memory) if sw_memory else 0
        legacy_max = max(legacy_memory) if legacy_memory else 0
        sw_avg = np.mean(sw_memory) if sw_memory else 0
        legacy_avg = np.mean(legacy_memory) if legacy_memory else 0
        
        stats_text = f'Executor: Max={sw_max:.1f}MB, Avg={sw_avg:.1f}MB\n'
        stats_text += f'Legacy: Max={legacy_max:.1f}MB, Avg={legacy_avg:.1f}MB'
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
               verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8),
               fontsize=10)

    def plot_cpu_comparison(self, ax):
        """Plot CPU usage comparison (top %CPU style)"""
        sw_times = self.sw_data.get('timestamps', [])
        sw_cpu = self.sw_data.get('cpu_percent', [])
        legacy_times = self.legacy_data.get('timestamps', [])
        legacy_cpu = self.legacy_data.get('cpu_percent', [])
        
        ax.plot(sw_times, sw_cpu, 'green', linewidth=2, label='Executor CPU%', marker='o', markersize=3)
        ax.plot(legacy_times, legacy_cpu, 'orange', linewidth=2, label='Legacy CPU%', marker='s', markersize=3)
        
        ax.set_title('CPU Usage Comparison (%CPU - top style)', fontweight='bold', fontsize=12)  # ✅ Fixed title
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('CPU Usage (%)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Add statistics
        sw_max = max(sw_cpu) if sw_cpu else 0
        legacy_max = max(legacy_cpu) if legacy_cpu else 0
        sw_avg = np.mean(sw_cpu) if sw_cpu else 0
        legacy_avg = np.mean(legacy_cpu) if legacy_cpu else 0
        
        stats_text = f'Executor: Max={sw_max:.1f}%, Avg={sw_avg:.1f}%\n'
        stats_text += f'Legacy: Max={legacy_max:.1f}%, Avg={legacy_avg:.1f}%'
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
               verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8),
               fontsize=10)

    def plot_thread_comparison(self, ax):
        """Plot thread count comparison (top THR style)"""
        sw_times = self.sw_data.get('timestamps', [])
        sw_threads = self.sw_data.get('threads', [])
        legacy_times = self.legacy_data.get('timestamps', [])
        legacy_threads = self.legacy_data.get('threads', [])
        
        ax.plot(sw_times, sw_threads, 'purple', linewidth=2, label='Executor Threads', marker='o', markersize=3)
        ax.plot(legacy_times, legacy_threads, 'brown', linewidth=2, label='Legacy Threads', marker='s', markersize=3)
        
        ax.set_title('Thread Count Comparison (THR - top style)', fontweight='bold', fontsize=12)  # ✅ Fixed title
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Number of Threads')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Add statistics
        sw_max = max(sw_threads) if sw_threads else 0
        legacy_max = max(legacy_threads) if legacy_threads else 0
        sw_avg = np.mean(sw_threads) if sw_threads else 0
        legacy_avg = np.mean(legacy_threads) if legacy_threads else 0
        
        stats_text = f'Executor: Max={sw_max:.0f}, Avg={sw_avg:.1f}\n'
        stats_text += f'Legacy: Max={legacy_max:.0f}, Avg={legacy_avg:.1f}'
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
               verticalalignment='top', bbox=dict(boxstyle='round', facecolor='plum', alpha=0.8),
               fontsize=10)

    def plot_virtual_memory_comparison(self, ax):
        """Plot virtual memory comparison (top VIRT style)"""
        sw_times = self.sw_data.get('timestamps', [])
        sw_virtual = self.sw_data.get('virtual_mb', [])
        legacy_times = self.legacy_data.get('timestamps', [])
        legacy_virtual = self.legacy_data.get('virtual_mb', [])
        
        ax.plot(sw_times, sw_virtual, 'cyan', linewidth=2, label='Executor Virtual', marker='o', markersize=3)
        ax.plot(legacy_times, legacy_virtual, 'magenta', linewidth=2, label='Legacy Virtual', marker='s', markersize=3)
        
        ax.set_title('Virtual Memory Comparison (VIRT - top style)', fontweight='bold', fontsize=12)  # ✅ Fixed title
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Virtual Memory (MB)')
        ax.legend()
        ax.grid(True, alpha=0.3)

    def print_comparison(self):  # ✅ Renamed method
        """Print top-style comparison summary"""
        print(f"\n📊 Top-style Framework Comparison")  # ✅ Fixed title
        print("=" * 60)
        
        # Memory comparison
        sw_mem = self.sw_data.get('memory_mb', [])
        legacy_mem = self.legacy_data.get('memory_mb', [])
        
        sw_mem_max = max(sw_mem) if sw_mem else 0
        sw_mem_avg = np.mean(sw_mem) if sw_mem else 0
        legacy_mem_max = max(legacy_mem) if legacy_mem else 0
        legacy_mem_avg = np.mean(legacy_mem) if legacy_mem else 0
        
        # CPU comparison
        sw_cpu = self.sw_data.get('cpu_percent', [])
        legacy_cpu = self.legacy_data.get('cpu_percent', [])
        
        sw_cpu_max = max(sw_cpu) if sw_cpu else 0
        sw_cpu_avg = np.mean(sw_cpu) if sw_cpu else 0
        legacy_cpu_max = max(legacy_cpu) if legacy_cpu else 0
        legacy_cpu_avg = np.mean(legacy_cpu) if legacy_cpu else 0
        
        # Thread comparison
        sw_threads = self.sw_data.get('threads', [])
        legacy_threads = self.legacy_data.get('threads', [])
        
        sw_thread_max = max(sw_threads) if sw_threads else 0
        sw_thread_avg = np.mean(sw_threads) if sw_threads else 0
        legacy_thread_max = max(legacy_threads) if legacy_threads else 0
        legacy_thread_avg = np.mean(legacy_threads) if legacy_threads else 0
        
        print(f"🧠 Memory (RSS) Usage:")
        print(f"{'Metric':<15} {'Executor':<15} {'Legacy':<15} {'Winner':<15}")
        print("-" * 60)
        print(f"{'Max Memory':<15} {sw_mem_max:<14.1f} {legacy_mem_max:<14.1f} {('Executor' if sw_mem_max < legacy_mem_max else 'Legacy'):<15}")
        print(f"{'Avg Memory':<15} {sw_mem_avg:<14.1f} {legacy_mem_avg:<14.1f} {('Executor' if sw_mem_avg < legacy_mem_avg else 'Legacy'):<15}")
        
        print(f"\n⚡ CPU Usage:")
        print(f"{'Max CPU':<15} {sw_cpu_max:<14.1f} {legacy_cpu_max:<14.1f} {('Executor' if sw_cpu_max < legacy_cpu_max else 'Legacy'):<15}")
        print(f"{'Avg CPU':<15} {sw_cpu_avg:<14.1f} {legacy_cpu_avg:<14.1f} {('Executor' if sw_cpu_avg < legacy_cpu_avg else 'Legacy'):<15}")
        
        print(f"\n🧵 Thread Count:")
        print(f"{'Max Threads':<15} {sw_thread_max:<14.0f} {legacy_thread_max:<14.0f} {('Executor' if sw_thread_max < legacy_thread_max else 'Legacy'):<15}")
        print(f"{'Avg Threads':<15} {sw_thread_avg:<14.1f} {legacy_thread_avg:<14.1f} {('Executor' if sw_thread_avg < legacy_thread_avg else 'Legacy'):<15}")
        
        # Overall winner
        sw_wins = 0
        legacy_wins = 0
        
        if sw_mem_avg < legacy_mem_avg: sw_wins += 1
        else: legacy_wins += 1
        
        if sw_cpu_avg < legacy_cpu_avg: sw_wins += 1
        else: legacy_wins += 1
        
        if sw_thread_avg < legacy_thread_avg: sw_wins += 1
        else: legacy_wins += 1
        
        print(f"\n🏆 Overall Winner: {'Executor' if sw_wins > legacy_wins else 'Legacy'} ({max(sw_wins, legacy_wins)}/3 metrics)")
        
        # Efficiency analysis
        print(f"\n📈 Efficiency Analysis:")
        if sw_mem_avg > 0 and legacy_mem_avg > 0:
            mem_ratio = legacy_mem_avg / sw_mem_avg
            print(f"   Memory: Legacy uses {mem_ratio:.1f}x memory compared to Executor")
        
        if sw_cpu_avg > 0 and legacy_cpu_avg > 0:
            cpu_ratio = legacy_cpu_avg / sw_cpu_avg
            print(f"   CPU: Legacy uses {cpu_ratio:.1f}x CPU compared to Executor")

def main():
    if len(sys.argv) != 3:
        print("Top-style Framework Comparison Tool")  # ✅ Fixed title
        print(f"Usage: {sys.argv[0]} <executor_result.json> <legacy_result.json>")  # ✅ Fixed filename
        print()
        print("Compare memory, CPU, and thread usage using top-style monitoring")  # ✅ Fixed description
        print()
        print("Example:")
        print(f"  {sys.argv[0]} executor_result.json legacy_result.json")  # ✅ Fixed filename
        return 1
    
    sw_file = sys.argv[1]
    legacy_file = sys.argv[2]
    
    print("🔄 Starting top-style comparison...")  # ✅ Fixed title
    print(f"Executor file: {sw_file}")
    print(f"Legacy file: {legacy_file}")
    
    visualizer = TopComparisonVisualizer()  # ✅ Use the new class
    
    if not visualizer.load_data(sw_file, legacy_file):
        return 1
    
    if visualizer.create_comparison_plots():  # ✅ Use the new method
        print("\n🎉 Top-style comparison completed successfully!")
        return 0
    else:
        print("\n❌ Comparison failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())