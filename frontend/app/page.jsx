"use client";
import { useEffect, useState } from "react";
import Laptop3D from "@/app/Laptop3D";
import { Activity, Thermometer, ShieldAlert, Zap } from "lucide-react";

export default function Dashboard() {
  // State to store real-time data from the Backend
  const [vitals, setVitals] = useState({
    current_temp: 42.0,
    predicted_temp: 45.0,
    timestamp: "--:--:--"
  });

  useEffect(() => {
    // Connect to the Python FastAPI WebSocket
    const socket = new WebSocket("ws://127.0.0.1:8000/ws");

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setVitals(data);
    };

    socket.onclose = () => console.log("WebSocket Disconnected");
    
    return () => socket.close();
  }, []);

  return (
    <main className="min-h-screen bg-black text-white p-8 selection:bg-blue-500">
      <div className="max-w-7xl mx-auto">
        {/* Top Navigation Bar */}
        <header className="flex justify-between items-center mb-12">
          <div className="flex items-center gap-3">
            <div className="bg-blue-600 p-2 rounded-lg"><Zap size={20} /></div>
            <h1 className="text-xl font-black tracking-widest uppercase">Deep Pulse <span className="text-blue-500 underline">v1</span></h1>
          </div>
          <div className="text-right">
            <p className="text-[10px] text-slate-500 font-bold uppercase tracking-[0.3em]">System Health</p>
            <p className="text-xs text-green-400 font-mono">ENCRYPTED_TUNNEL_ACTIVE</p>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* 3D Visualizer (Takes up 2 columns) */}
          <div className="lg:col-span-2 relative">
            <Laptop3D temp={vitals.current_temp} />
            <div className="absolute bottom-6 left-6 flex gap-4">
              <div className="bg-black/50 backdrop-blur-md p-4 rounded-2xl border border-white/10">
                <p className="text-[10px] text-slate-400 uppercase font-bold mb-1">Status</p>
                <div className="flex items-center gap-2">
                  <div className={`h-2 w-2 rounded-full animate-pulse ${vitals.current_temp < 80 ? 'bg-green-500' : 'bg-red-500'}`} />
                  <span className="text-xs font-mono">{vitals.current_temp < 80 ? 'OPTIMAL' : 'THERMAL_THROTTLE'}</span>
                </div>
              </div>
            </div>
          </div>

          {/* AI Metrics Sidebar */}
          <div className="flex flex-col gap-8">
            {/* Real-time Temp Card */}
            <div className="bg-[#0a0a0a] border border-white/5 p-8 rounded-4xl">
              <div className="flex items-center gap-2 text-slate-500 mb-6 uppercase text-[10px] font-bold tracking-widest">
                <Thermometer size={14} /> Hardware Sensor
              </div>
              <div className="flex items-baseline gap-2">
                <span className="text-7xl font-light tracking-tighter">{vitals.current_temp}</span>
                <span className="text-2xl text-slate-600">°C</span>
              </div>
            </div>

            {/* AI Prediction Card */}
            <div className="bg-blue-600 p-8 rounded-4xl shadow-2xl shadow-blue-500/20">
              <div className="flex items-center gap-2 text-blue-100/70 mb-6 uppercase text-[10px] font-bold tracking-widest">
                <Activity size={14} /> Transformer Prediction
              </div>
              <div className="flex items-baseline gap-2">
                <span className="text-7xl font-light text-white tracking-tighter">{vitals.predicted_temp}</span>
                <span className="text-2xl text-blue-200">°C</span>
              </div>
              <p className="text-xs text-blue-100/60 mt-6 leading-relaxed">
                AI Inference: Analyzing current workload to forecast thermal drift in the next 60s window.
              </p>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}