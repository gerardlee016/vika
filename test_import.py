try:
    from chemistry_platform.core import ChemicalCompound
    print('ChemicalCompound imported successfully')
except Exception as e:
    print(f'Error importing ChemicalCompound: {e}')
    import traceback
    traceback.print_exc()

try:
    from chemistry_platform.experiments import ExperimentEngine
    print('ExperimentEngine imported successfully')
except Exception as e:
    print(f'Error importing ExperimentEngine: {e}')
    import traceback
    traceback.print_exc()

try:
    from chemistry_platform.optimization import PathOptimizer
    print('PathOptimizer imported successfully')
except Exception as e:
    print(f'Error importing PathOptimizer: {e}')
    import traceback
    traceback.print_exc()

try:
    from chemistry_platform.analysis import IndustrialValueAnalyzer
    print('IndustrialValueAnalyzer imported successfully')
except Exception as e:
    print(f'Error importing IndustrialValueAnalyzer: {e}')
    import traceback
    traceback.print_exc()

print('\nAll imports tested!')