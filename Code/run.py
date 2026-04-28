import os
os.environ["PYTHONNET_RUNTIME"] = "coreclr"

import clr
import csv
import sys

sys.path.append("/usr/local/lib/dwsim")

clr.AddReference("/usr/local/lib/dwsim/DWSIM.Automation.dll")
clr.AddReference("/usr/local/lib/dwsim/DWSIM.Thermodynamics.dll")

from DWSIM.Automation import Automation3

print("Starting DWSIM Automation (.NET mode)...")

sim = Automation3()

flowsheet = sim.LoadFlowsheet("/home/user/Downloads/dwsim/baseline_simulation.dwxmz")

results = []

with open("/home/user/Downloads/dwsim/lhs_inputs.csv", "r") as f:
    reader = csv.DictReader(f)

    for i, row in enumerate(reader):
        print(f"\n Running case {i+1}")

        try:
            # OBJECTS
            feed = flowsheet.GetFlowsheetSimulationObject("1").GetAsObject()
            dist = flowsheet.GetFlowsheetSimulationObject("2").GetAsObject()
            bot  = flowsheet.GetFlowsheetSimulationObject("3").GetAsObject()

            col = flowsheet.GetFlowsheetSimulationObject("DCOL-1")

            #  FIXED ENERGY STREAMS
            E1  = flowsheet.GetFlowsheetSimulationObject("E1").GetAsObject()
            E2  = flowsheet.GetFlowsheetSimulationObject("E2").GetAsObject()

            # INPUTS
            feed.Temperature = float(row["Feed_Temp"])
            feed.Pressure    = float(row["Feed_Pressure"]) * 101325
            feed.MolarFlow   = 100.0

            comp = float(row["Feed_Composition"])

            feed.GetPhase("Overall").Compounds["Benzene"].MoleFraction = comp
            feed.GetPhase("Overall").Compounds["Toluene"].MoleFraction = 1.0 - comp

            col.NumberOfStages = int(float(row["Num_Stages"]))
            col.FeedStage      = int(float(row["Feed_Stage"]))
            col.RefluxRatio    = float(row["Reflux_Ratio"])

            # RUN
            sim.CalculateFlowsheet2(flowsheet)

            # OUTPUTS
            xD = dist.GetOverallComposition()[0]
            xB = bot.GetOverallComposition()[0]
            QC = abs(E1.EnergyFlow)
            QR = abs(E2.EnergyFlow)

            print(f" xD={xD:.4f}, xB={xB:.4f}, QC={QC:.2f}, QR={QR:.2f}")

            results.append([
                row["Feed_Temp"],
                row["Feed_Pressure"],
                row["Feed_Composition"],
                row["Num_Stages"],
                row["Feed_Stage"],
                row["Reflux_Ratio"],
                xD, xB, QC, QR
            ])

        except Exception as e:
            print(f"Error in case {i+1}: {e}")

with open("/home/user/Downloads/dwsim/Dataset.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Feed_Temp","Feed_Pressure","Feed_Composition",
        "Num_Stages","Feed_Stage","Reflux_Ratio",
        "xD","xB","QC","QR"
    ])
    writer.writerows(results)

print("\n DONE — dataset.csv created successfully!")
