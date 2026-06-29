<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; background-color: #1a1a1a; color: white; padding: 30px; }
        h1 { color: #ff4b4b; border-bottom: 2px solid #333; padding-bottom: 10px; }
        h3 { color: #cccccc; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; background-color: #262626; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #444; }
        th { background-color: #333; color: #ff4b4b; }
        .critical { background-color: #ffcccc; color: #cc0000; font-weight: bold; }
        .warning { background-color: #ffe6cc; color: #cc6600; font-weight: bold; }
        .normal { background-color: #e2f0d9; color: #385723; font-weight: bold; }
    </style>
</head>
<body>
    <h1>🏥 Biomedical Fleet Risk Management Engine</h1>
    <h3>Real-Time Central Clinical Alarm & Fleet Registry Matrix (OOP Presentation Copy)</h3>
    <table>
        <tr>
            <th>Asset ID</th>
            <th>Classification</th>
            <th>Current Wear Ratio</th>
            <th>Risk Profile</th>
            <th>Operational Status Alert</th>
        </tr>
        <tr>
            <td>XR-9000</td>
            <td>XRayMachine</td>
            <td>15/120 Hrs</td>
            <td>12.4%</td>
            <td><span class="normal">&nbsp;NORMAL&nbsp;</span></td>
        </tr>
        <tr>
            <td>DF-420</td>
            <td>Defibrillator</td>
            <td>8/80 Hrs</td>
            <td>41.5%</td>
            <td><span class="warning">&nbsp;WARNING&nbsp;</span></td>
        </tr>
        <tr>
            <td>VT-770</td>
            <td>MechanicalVentilator</td>
            <td>82/90 Hrs</td>
            <td>92.4%</td>
            <td><span class="critical">&nbsp;CRITICAL&nbsp;</span></td>
        </tr>
        <tr>
            <td>IP-105</td>
            <td>InfusionPump</td>
            <td>64/70 Hrs</td>
            <td>78.1%</td>
            <td><span class="critical">&nbsp;CRITICAL&nbsp;</span></td>
        </tr>
    </table>
</body>
</html>