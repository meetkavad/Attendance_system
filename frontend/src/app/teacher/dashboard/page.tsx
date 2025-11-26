"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { useAuth } from "@/lib/auth";

interface Class {
  id: number;
  name: string;
}

interface Student {
  id: number;
  student_name: string;
}

export default function TeacherDashboard() {
  const [classes, setClasses] = useState<Class[]>([]);
  const [selectedClass, setSelectedClass] = useState<number | null>(null);
  const [students, setStudents] = useState<Student[]>([]);
  const [attendanceDate, setAttendanceDate] = useState(
    new Date().toISOString().split("T")[0]
  );
  const [attendance, setAttendance] = useState<{ [key: number]: string }>({});
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const router = useRouter();
  const { isAuthenticated, clearTokens } = useAuth();

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }
    fetchClasses();
  }, []);

  useEffect(() => {
    if (selectedClass) {
      fetchStudents();
    }
  }, [selectedClass]);

  const fetchClasses = async () => {
    try {
      const response = await api.get("/classes/");
      setClasses(response.data);
    } catch (error) {
      console.error("Failed to fetch classes:", error);
    }
  };

  const fetchStudents = async () => {
    try {
      const response = await api.get(
        `/student-classes/class_students/?class_id=${selectedClass}`
      );
      setStudents(response.data);
      const initialAttendance: { [key: number]: string } = {};
      response.data.forEach((student: Student) => {
        initialAttendance[student.id] = "present";
      });
      setAttendance(initialAttendance);
    } catch (error) {
      console.error("Failed to fetch students:", error);
    }
  };

  const handleAttendanceChange = (studentId: number, status: string) => {
    setAttendance({ ...attendance, [studentId]: status });
  };

  const handleSubmit = async () => {
    setLoading(true);
    setMessage("");

    try {
      const attendances = Object.entries(attendance).map(
        ([studentId, status]) => ({
          student_id: parseInt(studentId),
          status,
        })
      );

      await api.post("/attendance/mark_bulk/", {
        class_id: selectedClass,
        date: attendanceDate,
        attendances,
      });

      setMessage("Attendance marked successfully!");
      setTimeout(() => setMessage(""), 3000);
    } catch (error: any) {
      setMessage(error.response?.data?.message || "Error marking attendance");
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    clearTokens();
    router.push("/login");
  };

  const handleExportCSV = async () => {
    try {
      const response = await api.get(
        `/attendance/export_csv/?class_id=${selectedClass}`,
        {
          responseType: "blob",
        }
      );
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `attendance_${selectedClass}.csv`);
      document.body.appendChild(link);
      link.click();
      link.parentNode?.removeChild(link);
    } catch (error) {
      console.error("Failed to export CSV:", error);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">
              Teacher Dashboard
            </h1>
            <p className="text-gray-600">Mark and manage student attendance</p>
          </div>
          <button onClick={handleLogout} className="btn-secondary">
            Logout
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        {message && (
          <div
            className={`mb-4 p-4 rounded ${
              message.includes("successfully") ? "bg-green-100" : "bg-red-100"
            }`}
          >
            {message}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {/* Class Selection */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4">Select Class</h2>
            <select
              className="input-field"
              value={selectedClass || ""}
              onChange={(e) => setSelectedClass(parseInt(e.target.value))}
            >
              <option value="">Choose a class...</option>
              {classes.map((cls) => (
                <option key={cls.id} value={cls.id}>
                  {cls.name}
                </option>
              ))}
            </select>
          </div>

          {/* Date Selection */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4">Attendance Date</h2>
            <input
              type="date"
              className="input-field"
              value={attendanceDate}
              onChange={(e) => setAttendanceDate(e.target.value)}
            />
          </div>

          {/* Actions */}
          <div className="card flex flex-col justify-end gap-2">
            <button
              onClick={handleSubmit}
              disabled={!selectedClass || loading}
              className="btn-primary disabled:opacity-50"
            >
              {loading ? "Saving..." : "Save Attendance"}
            </button>
            <button
              onClick={handleExportCSV}
              disabled={!selectedClass}
              className="btn-secondary disabled:opacity-50"
            >
              Export CSV
            </button>
          </div>
        </div>

        {/* Students List */}
        {selectedClass && (
          <div className="card">
            <h2 className="text-2xl font-bold mb-6">
              Students in Selected Class
            </h2>
            <div className="table-container">
              <table className="table">
                <thead>
                  <tr className="bg-gray-100">
                    <th>Student Name</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {students.map((student) => (
                    <tr key={student.id}>
                      <td className="font-medium">{student.student_name}</td>
                      <td>
                        <select
                          className="px-3 py-1 border border-gray-300 rounded"
                          value={attendance[student.id] || "present"}
                          onChange={(e) =>
                            handleAttendanceChange(student.id, e.target.value)
                          }
                        >
                          <option value="present">Present</option>
                          <option value="absent">Absent</option>
                        </select>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
