"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { useAuth } from "@/lib/auth";

interface AttendanceRecord {
  id: number;
  date: string;
  status: string;
}

interface Report {
  total_days: number;
  present_days: number;
  absent_days: number;
  percentage: number;
}

export default function StudentDashboard() {
  const [attendance, setAttendance] = useState<AttendanceRecord[]>([]);
  const [report, setReport] = useState<Report | null>(null);
  const [selectedMonth, setSelectedMonth] = useState(
    new Date().toISOString().slice(0, 7)
  );
  const [loading, setLoading] = useState(true);
  const router = useRouter();
  const { isAuthenticated, clearTokens, getUser } = useAuth();

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }
    fetchAttendance();
    fetchReport();
  }, [selectedMonth]);

  const fetchAttendance = async () => {
    try {
      const [year, month] = selectedMonth.split("-");
      const response = await api.get(
        `/attendance/monthly/?year=${year}&month=${month}`
      );
      setAttendance(response.data);
    } catch (error) {
      console.error("Failed to fetch attendance:", error);
    } finally {
      setLoading(false);
    }
  };

  const fetchReport = async () => {
    try {
      const response = await api.get("/attendance/report/");
      setReport(response.data);
    } catch (error) {
      console.error("Failed to fetch report:", error);
    }
  };

  const handleLogout = () => {
    clearTokens();
    router.push("/login");
  };

  const handleDownload = async () => {
    try {
      const response = await api.get("/attendance/export_csv/", {
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute(
        "download",
        `attendance_${new Date().toISOString().split("T")[0]}.csv`
      );
      document.body.appendChild(link);
      link.click();
      link.parentNode?.removeChild(link);
    } catch (error) {
      console.error("Failed to download report:", error);
    }
  };

  const user = getUser();

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">My Attendance</h1>
            <p className="text-gray-600">
              Welcome, {user?.first_name || "Student"}
            </p>
          </div>
          <button onClick={handleLogout} className="btn-secondary">
            Logout
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        {/* Summary Cards */}
        {report && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="card">
              <div className="text-gray-600 text-sm font-semibold mb-1">
                Total Days
              </div>
              <div className="text-3xl font-bold text-gray-800">
                {report.total_days}
              </div>
            </div>
            <div className="card">
              <div className="text-gray-600 text-sm font-semibold mb-1">
                Present Days
              </div>
              <div className="text-3xl font-bold text-green-600">
                {report.present_days}
              </div>
            </div>
            <div className="card">
              <div className="text-gray-600 text-sm font-semibold mb-1">
                Absent Days
              </div>
              <div className="text-3xl font-bold text-red-600">
                {report.absent_days}
              </div>
            </div>
            <div className="card">
              <div className="text-gray-600 text-sm font-semibold mb-1">
                Percentage
              </div>
              <div
                className={`text-3xl font-bold ${
                  report.percentage >= 75 ? "text-green-600" : "text-red-600"
                }`}
              >
                {report.percentage.toFixed(1)}%
              </div>
            </div>
          </div>
        )}

        {/* Controls */}
        <div className="card mb-8 flex items-center justify-between">
          <div>
            <label className="block text-gray-700 font-semibold mb-2">
              Select Month
            </label>
            <input
              type="month"
              className="input-field max-w-xs"
              value={selectedMonth}
              onChange={(e) => setSelectedMonth(e.target.value)}
            />
          </div>
          <button onClick={handleDownload} className="btn-primary">
            Download Report
          </button>
        </div>

        {/* Attendance Details */}
        <div className="card">
          <h2 className="text-2xl font-bold mb-6">
            Monthly Attendance Details
          </h2>
          {loading ? (
            <div className="text-center py-8">Loading...</div>
          ) : attendance.length > 0 ? (
            <div className="table-container">
              <table className="table">
                <thead>
                  <tr className="bg-gray-100">
                    <th>Date</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {attendance.map((record) => (
                    <tr key={record.id}>
                      <td className="font-medium">
                        {new Date(record.date).toLocaleDateString("en-US", {
                          weekday: "long",
                          year: "numeric",
                          month: "long",
                          day: "numeric",
                        })}
                      </td>
                      <td>
                        <span
                          className={
                            record.status === "present"
                              ? "badge-present"
                              : "badge-absent"
                          }
                        >
                          {record.status.charAt(0).toUpperCase() +
                            record.status.slice(1)}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              No attendance records for this month
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
