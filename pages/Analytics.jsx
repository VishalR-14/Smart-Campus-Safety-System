function Analytics() {
  return (
    <div>
      <h1 className="text-xl text-cyan-400 mb-4">Analytics</h1>

      <div className="grid grid-cols-3 gap-4">
        <div className="bg-[#13263D] p-4 rounded-xl">
          <p>Total Alerts</p>
          <h2 className="text-2xl">120</h2>
        </div>

        <div className="bg-[#13263D] p-4 rounded-xl">
          <p>Violence Cases</p>
          <h2 className="text-2xl">8</h2>
        </div>

        <div className="bg-[#13263D] p-4 rounded-xl">
          <p>Weapon Detections</p>
          <h2 className="text-2xl">3</h2>
        </div>
      </div>
    </div>
  );
}

export default Analytics;