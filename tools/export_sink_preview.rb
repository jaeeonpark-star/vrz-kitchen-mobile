# encoding: UTF-8
# 싱크대장 3D 미리보기 파일 내보내기 (모바일 앱용)
#
# 사용법 (SketchUp 2024):
#   1) 싱크대장 컴포넌트/그룹 하나만 선택
#   2) Window → Ruby Console 에서 아래 한 줄 실행
#      load 'd:/박재언/vrz-kitchen-mobile/tools/export_sink_preview.rb'
#   3) 프로젝트 폴더에 vrz_default_sink_base.js 가 생성됨
#
# 출력 형식은 하부수납장 파일(vrz_default_lower_storage.js)과 같다.
#   window.VRZ_DEFAULT_SINK_BASE = { schema, version, kind:'sink_base', units:'mm', axis:'Z-up',
#                                    vrz_inputs:{...}, triangles:N, meshes:[{positions,path,material}] };
# 좌표는 선택한 장의 로컬 좌표(mm, Z-up). 입력값은 모델에 저장된 VRZ_CABINET_META/source_json 을 쓴다.

require 'json'

module VRZSinkPreviewExport
  META_DICT = 'VRZ_CABINET_META'.freeze
  SOURCE_KEY = 'source_json'.freeze
  OUT_NAME = 'vrz_default_sink_base.js'.freeze
  INCH_TO_MM = 25.4

  # 싱크대장 입력값 키. source_json 에 없으면 PC 바인드 이름(_sink 접미사)을 찾아본다.
  REQUIRED_KEYS = %w[width depth body_height kick_height top_thickness counter_height].freeze
  SINK_ALIASES = {
    'width' => 'width_sink', 'depth' => 'depth_sink', 'body_height' => 'body_height_sink',
    'door_count' => 'door_count_sink', 'mokchanel_type' => 'sink_mokchanel_type'
  }.freeze

  module_function

  def run
    model = Sketchup.active_model
    sel = model.selection.to_a
    unless sel.size == 1 && (sel[0].is_a?(Sketchup::Group) || sel[0].is_a?(Sketchup::ComponentInstance))
      UI.messagebox('싱크대장 하나(그룹 또는 컴포넌트)만 선택하세요.')
      return
    end
    root = sel[0]
    inputs = read_inputs(root)
    unless inputs
      UI.messagebox("선택한 장에 VRZ 입력값(source_json)이 없습니다.\n싱크대장을 생성한 뒤 다시 실행하세요.")
      return
    end
    missing = REQUIRED_KEYS.reject { |k| number?(inputs[k]) }
    if missing.any?
      UI.messagebox("입력값이 부족합니다: #{missing.join(', ')}\n프로젝트 폴더 파일을 만들지 않았습니다.")
      return
    end

    meshes = []
    root_name = display_name(root)
    collect(root.definition.entities, Geom::Transformation.new, [root_name], meshes)
    if meshes.empty?
      UI.messagebox('보이는 면이 없습니다. 숨김 해제 후 다시 실행하세요.')
      return
    end

    triangles = meshes.sum { |m| m[:positions].size / 9 }
    payload = {
      'schema' => 'vrz-kitchen.cabinet-preview', 'version' => 1, 'kind' => 'sink_base',
      'units' => 'mm', 'axis' => 'Z-up', 'vrz_inputs' => inputs,
      'triangles' => triangles,
      'meshes' => meshes.map { |m| { 'positions' => m[:positions], 'path' => m[:path], 'material' => m[:material] } }
    }

    out = File.expand_path(File.join(__dir__, '..', OUT_NAME))
    File.write(out, "window.VRZ_DEFAULT_SINK_BASE = #{JSON.generate(payload)};\n", mode: 'w:UTF-8')
    UI.messagebox("싱크대장 미리보기 파일을 저장했습니다.\n#{out}\n삼각형 #{triangles}개, 메시 #{meshes.size}개")
  rescue StandardError => e
    UI.messagebox("내보내기 실패: #{e.message}")
  end

  def display_name(entity)
    name = entity.name.to_s
    name.empty? ? entity.definition.name.to_s : name
  end

  def number?(v)
    v.is_a?(Numeric) && v.finite?
  end

  # 모델 속성 → source_json 파싱. 인스턴스 → 정의 순서로 찾는다(플러그인과 동일).
  def read_inputs(entity)
    js = entity.get_attribute(META_DICT, SOURCE_KEY)
    js = entity.definition.get_attribute(META_DICT, SOURCE_KEY) if js.to_s.strip.empty?
    return nil if js.to_s.strip.empty?
    raw = JSON.parse(js.to_s)
    SINK_ALIASES.each do |key, alias_key|
      raw[key] = raw[alias_key] if raw[key].nil? && !raw[alias_key].nil?
    end
    raw
  end

  def visible_entity?(e)
    e.visible? && e.layer.visible?
  end

  # 로컬 좌표 기준으로 면을 삼각형 메시로 모은다. 면 하나 = 메시 하나.
  def collect(entities, tr, path, out)
    entities.each do |e|
      next unless visible_entity?(e)
      case e
      when Sketchup::Face
        add_face(e, tr, path, out)
      when Sketchup::Group
        collect(e.entities, tr * e.transformation, path + [display_name(e)], out)
      when Sketchup::ComponentInstance
        collect(e.definition.entities, tr * e.transformation, path + [display_name(e)], out)
      end
    end
  end

  def add_face(face, tr, path, out)
    mesh = face.mesh(0)
    mat = (face.material || face.back_material)
    material = mat ? mat.name.to_s : 'default'
    positions = []
    mesh.polygons.each do |poly|
      idx = poly.map(&:abs)
      (1...(idx.size - 1)).each do |k|
        [idx[0], idx[k], idx[k + 1]].each do |i|
          pt = tr * mesh.point_at(i)
          positions.push(*[pt.x, pt.y, pt.z].map { |v| (v * INCH_TO_MM).round(4) })
        end
      end
    end
    return if positions.empty?
    out << { positions: positions, path: path.dup, material: material }
  end
end

VRZSinkPreviewExport.run
