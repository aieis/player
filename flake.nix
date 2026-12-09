{
  description = "rrvp";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }: {
    packages = nixpkgs.lib.genAttrs [ "x86_64-linux" "aarch64-linux" ] (system:
      with nixpkgs.legacyPackages.${system}; {
        default = stdenv.mkDerivation {
          pname = "rrvp";
          version = "0.1.0";
          src = ./.;

          nativeBuildInputs = [ pkg-config wrapGAppsHook3 ];

          buildInputs = [
            glfw
            glib
            libGL
            ffmpeg
            gst_all_1.gstreamer
            gst_all_1.gst-plugins-base
            gst_all_1.gst-plugins-good
            gst_all_1.gst-plugins-bad
            gst_all_1.gst-plugins-ugly
            gst_all_1.gst-libav
          ];
        };
      });

    devShells = nixpkgs.lib.genAttrs [ "x86_64-linux" "aarch64-linux" ] (system:
      with nixpkgs.legacyPackages.${system}; {
        default = mkShell {
          inputsFrom = [ self.packages.${system}.default ];
          packages = [ gdb ];
        };
      });
  };
}
