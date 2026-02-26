"use client";

export default function ServicesVideoStrip({ videos = [] }) {
  if (!videos.length) return null;

  const loopVideos = [...videos, ...videos];

  return (
    <section className="mx-auto mt-10 max-w-5xl border-b border-slate-200/15 pb-10">
      <h3 className="font-display text-3xl font-semibold text-slate-100">Service Videos</h3>
      <p className="mt-2 text-sm text-slate-400">Quick previews of actual travel experiences.</p>

      <div className="video-strip-wrap mt-6 overflow-hidden">
        <div className="video-strip-track flex w-max gap-4">
          {loopVideos.map((video, index) => (
            <article
              key={`${video.id}-${index}`}
              className="w-[320px] overflow-hidden rounded-lg border border-slate-200/20 bg-white/5"
            >
              <video
                className="h-44 w-full object-cover"
                src={video.src}
                poster={video.poster}
                controls
                preload="metadata"
              />
              <p className="px-3 py-2 text-xs font-semibold text-slate-300">{video.title}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
