/**
 * Quy ước hệ tọa độ cục bộ của cây thông Noel 3D (Tree Local Space):
 * - Gốc tọa độ (0, 0, 0) nằm tại chân gốc cây trên mặt đất.
 * - Trục Y hướng thẳng lên trên từ gốc đến đỉnh cây.
 * - Trục X là chiều ngang, trục Z là chiều sâu hướng về phía người nhìn.
 * - Vector pháp tuyến (normalX, normalY, normalZ) xác định hướng bề mặt tán cây
 *   để xoay vật thể trang trí hướng ra ngoài.
 */
export interface TreeCoordinates {
  positionX: number;
  positionY: number;
  positionZ: number;
  normalX: number;
  normalY: number;
  normalZ: number;
}
