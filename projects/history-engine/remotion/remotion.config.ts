import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
// Use angle/swiftshader for reliable headless WebGL Three.js rendering on Windows/Linux
Config.setChromiumOpenGlRenderer("angle");
