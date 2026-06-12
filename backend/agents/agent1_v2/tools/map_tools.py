import os
import folium


class MapsTool:

    DRIVER_COLORS  = ["blue", "darkred", "darkgreen", "purple", "orange", "darkblue", "cadetblue"]
    PRIORITY_COLORS = {"HIGH": "#EF4444", "NORMAL": "#F59E0B", "LOW": "#22C55E"}

    def __init__(self, output_dir=None):
        if output_dir is None:
            output_dir = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "../../../output/maps")
            )
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _road_polyline(self, route, start_lat, start_lon):
        """
        Extract OSRM road geometry stored on route orders by RouteOptimizer.
        Returns [[lat, lon], ...] for real road path, or straight-line fallback.
        """
        # OSRM geometry stored on first order as [[lon, lat], ...]
        for order in route:
            geom = order.get("_osrm_geometry")
            if geom:
                # Convert [lon, lat] -> [lat, lon] for Folium
                return [[pt[1], pt[0]] for pt in geom]

        # Fallback: straight lines driver -> stops
        coords = [[start_lat, start_lon]]
        for o in route:
            coords.append([o["lat"], o["lon"]])
        return coords

    def build_driver_map(self, driver, route, route_stats=None):
        driver_id = driver["driver_id"]
        start_lat = driver.get("lat", 13.08)
        start_lon = driver.get("lon", 80.27)
        distance  = route_stats.get("distance_km", 0) if route_stats else 0

        fmap = folium.Map(location=[start_lat, start_lon], zoom_start=14, tiles="CartoDB positron")

        # ── Legend ────────────────────────────────────────────────
        legend_html = f"""
        <div style="position:fixed;bottom:30px;left:30px;z-index:1000;
                    background:white;padding:12px 16px;border-radius:8px;
                    box-shadow:0 2px 8px rgba(0,0,0,0.2);font-family:sans-serif;font-size:13px;">
            <b>{driver_id} Route</b><br>
            <span style="color:#666">Stops: {len(route)} &nbsp;|&nbsp;
            Road Distance: {distance:.2f} km</span><br><br>
            <span style="color:{self.PRIORITY_COLORS['HIGH']}">&#9679;</span> HIGH &nbsp;
            <span style="color:{self.PRIORITY_COLORS['NORMAL']}">&#9679;</span> NORMAL &nbsp;
            <span style="color:{self.PRIORITY_COLORS['LOW']}">&#9679;</span> LOW
        </div>
        """
        fmap.get_root().html.add_child(folium.Element(legend_html))

        # ── Driver start marker ───────────────────────────────────
        folium.Marker(
            location=[start_lat, start_lon],
            popup=folium.Popup(
                f"<b>{driver_id}</b><br>Start Position<br>"
                f"Stops: {len(route)}<br>"
                f"Road Distance: {distance:.2f} km",
                max_width=220
            ),
            icon=folium.Icon(color="blue", icon="home", prefix="fa")
        ).add_to(fmap)

        # ── Stop markers ──────────────────────────────────────────
        for idx, order in enumerate(route):
            lat      = order["lat"]
            lon      = order["lon"]
            priority = order.get("priority", "NORMAL")
            order_id = order["order_id"]
            address  = order.get("address", "")
            color    = self.PRIORITY_COLORS.get(priority, "#9CA3AF")

            folium.CircleMarker(
                location=[lat, lon],
                radius=10,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.9,
                popup=folium.Popup(
                    f"<b>Stop {idx + 1} / {len(route)}</b><br>"
                    f"Order: <b>{order_id}</b><br>"
                    f"Priority: <b>{priority}</b><br>"
                    f"Address: {address}<br>"
                    f"Lat: {lat}, Lon: {lon}",
                    max_width=240
                )
            ).add_to(fmap)

            folium.Marker(
                location=[lat, lon],
                icon=folium.DivIcon(
                    html=f'<div style="font-size:11px;font-weight:bold;color:#fff;'
                         f'background:{color};border-radius:50%;width:22px;height:22px;'
                         f'text-align:center;line-height:22px;'
                         f'box-shadow:0 1px 3px rgba(0,0,0,0.4);">{idx + 1}</div>',
                    icon_size=(22, 22),
                    icon_anchor=(11, 11)
                )
            ).add_to(fmap)

        # ── Real road polyline from OSRM ──────────────────────────
        road_coords = self._road_polyline(route, start_lat, start_lon)
        folium.PolyLine(
            locations=road_coords,
            color="#2563EB",
            weight=4,
            opacity=0.8,
            tooltip=f"{driver_id}: {len(route)} stops | {distance:.2f} km road distance"
        ).add_to(fmap)
        if road_coords:
            fmap.fit_bounds(road_coords)

        path = os.path.join(self.output_dir, f"{driver_id}_route.html")
        fmap.save(path)
        return path

    def build_fleet_map(self, drivers, routes, route_distances=None):
        route_distances = route_distances or {}

        if not drivers:
            raise ValueError("No drivers provided")
        all_lats   = [d.get("lat", 13.08) for d in drivers]
        all_lons   = [d.get("lon", 80.27) for d in drivers]
        center_lat = sum(all_lats) / len(all_lats)
        center_lon = sum(all_lons) / len(all_lons)

        fmap = folium.Map(location=[center_lat, center_lon], zoom_start=13, tiles="CartoDB positron")
        driver_map = {d["driver_id"]: d for d in drivers}

        # ── Fleet legend ──────────────────────────────────────────
        legend_rows = ""
        for idx, driver in enumerate(drivers):
            d_id  = driver["driver_id"]
            color = self.DRIVER_COLORS[idx % len(self.DRIVER_COLORS)]
            stops = len(routes.get(d_id, []))
            dist  = route_distances.get(d_id, 0)
            legend_rows += (
                f'<span style="color:{color}">&#9679;</span> '
                f'<b>{d_id}</b>: {stops} stops, {dist:.1f}km road<br>'
            )

        legend_html = f"""
        <div style="position:fixed;bottom:30px;left:30px;z-index:1000;
                    background:white;padding:12px 16px;border-radius:8px;
                    box-shadow:0 2px 8px rgba(0,0,0,0.2);font-family:sans-serif;font-size:13px;">
            <b>Fleet Overview</b><br><br>{legend_rows}
        </div>
        """
        fmap.get_root().html.add_child(folium.Element(legend_html))
        all_route_coords = []
        for idx, (driver_id, route) in enumerate(routes.items()):
            driver    = driver_map.get(driver_id, {})
            color     = self.DRIVER_COLORS[idx % len(self.DRIVER_COLORS)]
            start_lat = driver.get("lat", center_lat)
            start_lon = driver.get("lon", center_lon)
            dist      = route_distances.get(driver_id, 0)

            # Driver start marker
            folium.Marker(
                location=[start_lat, start_lon],
                popup=folium.Popup(
                    f"<b>{driver_id}</b><br>"
                    f"Orders: {len(route)}<br>"
                    f"Road Distance: {dist:.2f} km",
                    max_width=200
                ),
                icon=folium.Icon(color=color, icon="car", prefix="fa")
            ).add_to(fmap)

            # Stop markers
            for stop_idx, order in enumerate(route):
                lat, lon = order["lat"], order["lon"]
                priority = order.get("priority", "NORMAL")
                p_color  = self.PRIORITY_COLORS.get(priority, "#9CA3AF")

                folium.CircleMarker(
                    location=[lat, lon],
                    radius=7,
                    color=p_color,
                    fill=True,
                    fill_color=p_color,
                    fill_opacity=0.85,
                    popup=folium.Popup(
                        f"<b>{driver_id}</b> Stop {stop_idx + 1}<br>"
                        f"Order: {order['order_id']}<br>"
                        f"Priority: {priority}<br>"
                        f"Address: {order.get('address', '')}",
                        max_width=200
                    )
                ).add_to(fmap)

            # Real road polyline
            road_coords = self._road_polyline(route, start_lat, start_lon)
            all_route_coords.extend(road_coords)
            folium.PolyLine(
                locations=road_coords,
                color=color,
                weight=3,
                opacity=0.75,
                tooltip=f"{driver_id}: {len(route)} stops | {dist:.2f}km"
            ).add_to(fmap)

        path = os.path.join(self.output_dir, "fleet_overview.html")
        fmap.save(path)
        return path
