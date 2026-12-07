import { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import type { FeatureCollection } from "geojson";

export interface GeoData {
  land: FeatureCollection;
  /** Natural Earth 1:10m land, simplified: used for close-ups */
  landHi?: FeatureCollection;
  rivers: FeatureCollection;
  lakes: FeatureCollection;
}

let cache: GeoData | null = null;
let pending: Promise<GeoData> | null = null;

function load(): Promise<GeoData> {
  if (cache) return Promise.resolve(cache);
  if (!pending) {
    const get = (n: string) => fetch(staticFile(`geo/${n}.json`)).then((r) => r.json() as Promise<FeatureCollection>);
    pending = Promise.all([get("land"), get("rivers"), get("lakes"), get("land_hi").catch(() => undefined)]).then(([land, rivers, lakes, landHi]) => {
      cache = { land, rivers, lakes, landHi };
      return cache;
    });
  }
  return pending;
}

/** Natural Earth land / rivers / lakes, loaded once per render worker. */
export function useGeo(): GeoData | null {
  const [data, setData] = useState<GeoData | null>(cache);
  const [handle] = useState(() => (cache ? null : delayRender("load geo")));
  useEffect(() => {
    if (cache) {
      if (handle !== null) continueRender(handle);
      return;
    }
    load()
      .then((d) => {
        setData(d);
        if (handle !== null) continueRender(handle);
      })
      .catch((e) => {
        console.error(e);
        if (handle !== null) continueRender(handle);
      });
  }, [handle]);
  return data;
}

/** Hand the geometry over directly (tests and tools that run without a browser). */
export function primeGeo(data: GeoData) {
  cache = data;
}
