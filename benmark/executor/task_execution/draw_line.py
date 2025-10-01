import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import sys
import os

def create_framework_comparison_line_chart(sw_csv='execution_times.csv', 
                                         legacy_csv='legacy_execution_times.csv',
                                         output_file='framework_comparison_line.png'):
    """
    Compare Executor vs Legacy Looper in single line chart
    Each framework shows one line combining all tasks (light + heavy)
    """
    
    # Check if files exist
    if not os.path.exists(sw_csv):
        print(f"Error: {sw_csv} not found!")
        return
    if not os.path.exists(legacy_csv):
        print(f"Error: {legacy_csv} not found!")
        return
    
    # Read data
    try:
        sw_df = pd.read_csv(sw_csv)
        legacy_df = pd.read_csv(legacy_csv)
        print(f"Loaded Executor: {len(sw_df)} tasks")
        print(f"Loaded Legacy Looper: {len(legacy_df)} tasks")
    except Exception as e:
        print(f"Error reading CSV files: {e}")
        return
    
    # Create the plot
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Sort by Task_ID for proper line connection
    sw_sorted = sw_df.sort_values('Task_ID')
    legacy_sorted = legacy_df.sort_values('Task_ID')
    
    # Plot Executor Framework (Green line)
    ax.plot(sw_sorted['Task_ID'], sw_sorted['Execution_Time_ms'],
           'o-', color='green', linewidth=3, markersize=8,
           label='Executor Framework', markerfacecolor='lightgreen',
           markeredgecolor='darkgreen', markeredgewidth=1.5)
    
    # Plot Legacy Looper (Red line)
    ax.plot(legacy_sorted['Task_ID'], legacy_sorted['Execution_Time_ms'],
           's-', color='red', linewidth=3, markersize=8,
           label='Legacy Looper', markerfacecolor='lightcoral',
           markeredgecolor='darkred', markeredgewidth=1.5)
    
    # Customize axes
    ax.set_xlabel('Task ID', fontsize=14, fontweight='bold')
    ax.set_ylabel('Execution Time (ms)', fontsize=14, fontweight='bold')
    ax.set_title('Framework Performance Comparison', fontsize=16, fontweight='bold', pad=20)
    
    # Grid and background styling (similar to scalability chart)
    ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
    ax.set_facecolor('#f8f9fa')
    
    # Legend with styling
    ax.legend(fontsize=13, loc='upper left', frameon=True,
              fancybox=True, shadow=True, framealpha=0.9,
              edgecolor='black', facecolor='white')
    
    # Set axis limits
    all_task_ids = pd.concat([sw_sorted['Task_ID'], legacy_sorted['Task_ID']])
    ax.set_xlim(all_task_ids.min() - 0.5, all_task_ids.max() + 0.5)
    
    all_times = pd.concat([sw_sorted['Execution_Time_ms'], legacy_sorted['Execution_Time_ms']])
    ax.set_ylim(0, all_times.max() * 1.1)
    
    # Add value annotations for key points (optional)
    # Annotate max values
    sw_max_idx = sw_sorted['Execution_Time_ms'].idxmax()
    legacy_max_idx = legacy_sorted['Execution_Time_ms'].idxmax()
    
    sw_max_task = sw_sorted.loc[sw_max_idx]
    legacy_max_task = legacy_sorted.loc[legacy_max_idx]
    
    ax.annotate(f'{sw_max_task["Execution_Time_ms"]:.1f}ms', 
                xy=(sw_max_task['Task_ID'], sw_max_task['Execution_Time_ms']),
                xytext=(5, 5), textcoords='offset points', fontsize=10,
                color='darkgreen', weight='bold')
    
    ax.annotate(f'{legacy_max_task["Execution_Time_ms"]:.1f}ms',
                xy=(legacy_max_task['Task_ID'], legacy_max_task['Execution_Time_ms']),
                xytext=(5, 5), textcoords='offset points', fontsize=10,
                color='darkred', weight='bold')
    
    # Tight layout
    plt.tight_layout()
    
    # Save with high DPI
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Chart saved as: {output_file}")
    plt.show()
    
    # Print comparison statistics
    print_comparison_statistics(sw_df, legacy_df)

def print_comparison_statistics(sw_df, legacy_df):
    """Print detailed comparison statistics"""
    print("\n" + "="*60)
    print("FRAMEWORK PERFORMANCE COMPARISON")
    print("="*60)
    
    sw_times = sw_df['Execution_Time_ms']
    legacy_times = legacy_df['Execution_Time_ms']
    
    print(f"\nExecutor Framework:")
    print(f"  Tasks: {len(sw_times)}")
    print(f"  Mean: {sw_times.mean():.2f} ms")
    print(f"  Min: {sw_times.min():.2f} ms")
    print(f"  Max: {sw_times.max():.2f} ms")
    print(f"  Median: {sw_times.median():.2f} ms")
    print(f"  Std Dev: {sw_times.std():.2f} ms")
    
    print(f"\nLegacy Looper:")
    print(f"  Tasks: {len(legacy_times)}")
    print(f"  Mean: {legacy_times.mean():.2f} ms")
    print(f"  Min: {legacy_times.min():.2f} ms")
    print(f"  Max: {legacy_times.max():.2f} ms")
    print(f"  Median: {legacy_times.median():.2f} ms")
    print(f"  Std Dev: {legacy_times.std():.2f} ms")
    
    # Performance comparison
    print(f"\nPerformance Improvement:")
    if legacy_times.mean() > sw_times.mean():
        improvement = ((legacy_times.mean() - sw_times.mean()) / legacy_times.mean()) * 100
        print(f"  Executor is {improvement:.1f}% faster on average")
    else:
        degradation = ((sw_times.mean() - legacy_times.mean()) / legacy_times.mean()) * 100
        print(f"  Executor is {degradation:.1f}% slower on average")
    
    print(f"  Max time ratio: {legacy_times.max() / sw_times.max():.2f}x")
    print(f"  Mean time ratio: {legacy_times.mean() / sw_times.mean():.2f}x")

def main():
    """Main function with flexible argument handling"""
    
    # Default file names
    sw_csv = 'execution_times.csv'
    legacy_csv = 'legacy_execution_times.csv'
    output_file = 'framework_comparison_line.png'
    
    if len(sys.argv) == 1:
        # No arguments - use defaults
        print("Using default files:")
        print(f"  Executor: {sw_csv}")
        print(f"  Legacy Looper: {legacy_csv}")
        print(f"  Output: {output_file}")
        
    elif len(sys.argv) == 2:
        # One argument - show help
        if sys.argv[1] in ['-h', '--help', 'help']:
            print("Usage:")
            print("  python3 draw_line.py                              # Use default files")
            print("  python3 draw_line.py sw.csv legacy.csv             # Specify both files")
            print("  python3 draw_line.py sw.csv legacy.csv output.png  # Specify all files")
            print()
            print("Default files:")
            print(f"  Executor: {sw_csv}")
            print(f"  Legacy Looper: {legacy_csv}")
            print(f"  Output: {output_file}")
            return
        else:
            print("Error: Need both Executor and Legacy Looper CSV files")
            print("Use 'python3 draw_line.py help' for usage info")
            return
            
    elif len(sys.argv) == 3:
        # Two arguments - both CSV files
        sw_csv = sys.argv[1]
        legacy_csv = sys.argv[2]
        
    elif len(sys.argv) == 4:
        # Three arguments - both CSV files + output
        sw_csv = sys.argv[1]
        legacy_csv = sys.argv[2]
        output_file = sys.argv[3]
        
    else:
        print("Error: Too many arguments")
        print("Use 'python3 draw_line.py help' for usage info")
        return
    
    # Create the comparison chart
    create_framework_comparison_line_chart(sw_csv, legacy_csv, output_file)

if __name__ == "__main__":
    main()