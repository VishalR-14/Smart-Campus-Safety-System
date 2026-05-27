function LiveFeed() {
  return (
    <div>
      <h1 className="text-xl text-cyan-400 mb-4">Live Feed</h1>

      <div className="border border-cyan-400 rounded-xl p-4">
        <video
          autoPlay
          playsInline
          className="w-full rounded-lg"
          ref={(video) => {
            if (video) {
              navigator.mediaDevices.getUserMedia({ video: true })
                .then(stream => {
                  video.srcObject = stream;
                });
            }
          }}
        />
      </div>
    </div>
  );
}

export default LiveFeed;