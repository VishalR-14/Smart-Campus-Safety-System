function Settings() {
  return (
    <div>
      <h1 className="text-xl text-cyan-400 mb-4">Settings</h1>

      <div className="bg-[#13263D] p-4 rounded-xl">
        <p>Camera Status: Active</p>
        <p>AI Model: YOLOv5</p>

        <button className="mt-4 bg-cyan-500 px-4 py-2 rounded">
          Reset System
        </button>
      </div>
    </div>
  );
}

export default Settings;